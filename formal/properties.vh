// Formal-only instrumentation: explicit previous-state registers avoid
// clocked-check lowering ambiguities. No program RAM initial value assumed.
reg f_seen=0;
reg f_reset, f_active, f_abort, f_invalid, f_drive_reject, f_shift_reject;
reg [23:0] f_budget, f_remaining;
reg [7:0] f_allowed, f_od, f_data;
reg [15:0] f_tx;
reg [63:0] f_valid;
reg [5:0] f_index;
reg [31:0] f_word;
always @(posedge clk) begin
    f_seen <= 1;
    f_reset <= !(rst_n && ena);
    f_active <= rst_n && ena && running;
    f_abort <= abort_now;
    f_budget <= budget; f_remaining <= remaining;
    f_allowed <= allowed; f_od <= od_only;
    f_valid <= valid; f_data <= data; f_tx <= tx;
    // Arbitrary address sampled from unconstrained input; check same address
    // at the following edge, regardless of changes to input.
    f_index <= ui_in[5:0]; f_word <= mem[ui_in[5:0]];
    f_invalid <= remaining > 1 && delay_left == 0 && (pc[6] || !valid[pc[5:0]]);
    f_drive_reject <= remaining > 1 && delay_left == 0 && !pc[6] && valid[pc[5:0]] && op == 1 && drive_violation;
    f_shift_reject <= remaining > 1 && delay_left == 0 && !pc[6] && valid[pc[5:0]] && (op == 5 || op == 11) && (side_mask & pin_mask) == 0 && ins[7:0] != 0 && shift_violation;
end
always @* begin
    if (!f_seen) assume(!rst_n);
    if (f_seen) begin
        assert(!running || ((oe & (~allowed | (data & od_only))) == 0));
        assert(!running || (remaining != 0 && !done && !fault));
        assert(!done || !fault);
        assert(running || oe == 0);
        assert(running || uio_oe == 0);
        if (!rst_n || !ena) assert(uio_oe == 0);
        if (f_reset) begin
            assert(!running && !done && !fault && valid == 0 && oe == 0);
            assert(budget == 24'hffffff && allowed == 8'hff && od_only == 0);
        end
        if (f_active) begin
            assert(budget == f_budget);
            assert(allowed == f_allowed);
            assert(od_only == f_od);
            assert(valid == f_valid);
            assert(mem[f_index] == f_word);
            if (f_abort) assert(!running && !fault && !done && oe == 0);
            else begin
                if (f_remaining != 0) assert(remaining == f_remaining-24'd1);
                if (f_remaining == 1) assert(!running && oe == 0 && (done || fault));
                if (f_invalid) assert(!running && fault && reason == 1 && oe == 0);
                if (f_drive_reject) assert(!running && fault && reason == 3 && oe == 0 && data == f_data);
                if (f_shift_reject) assert(!running && fault && reason == 3 && oe == 0 && data == f_data && tx == f_tx);
            end
        end
    end
end
