// Injected only into the formal copy of the real RTL; not in tapeout source.
reg f_seen=0;
always @(posedge clk) begin
    f_seen <= 1;
    if (!f_seen) assume(!rst_n);
    if (f_seen) begin
        assert(!running || ((oe & (~allowed | (data & od_only))) == 0));
        assert(!running || (remaining != 0 && !done && !fault));
        assert(running || uio_oe == 0);
        if (!rst_n || !ena) assert(uio_oe == 0);
        if (!$past(rst_n && ena)) begin
            assert(!running && !done && !fault && valid == 0 && oe == 0);
            assert(budget == 24'hffffff && allowed == 8'hff && od_only == 0);
        end
        if ($past(rst_n && ena && running)) begin
            assert(budget == $past(budget));
            assert(allowed == $past(allowed));
            assert(od_only == $past(od_only));
            assert(valid == $past(valid));
            if ($past(abort_now)) assert(!running && !fault && !done && oe == 0);
            else begin
                if ($past(remaining != 0)) assert(remaining == $past(remaining)-24'd1);
                if ($past(remaining == 1)) assert(!running && oe == 0 && (done || fault));
                if ($past(remaining > 1 && delay_left == 0 && (pc[6] || !valid[pc[5:0]])))
                    assert(!running && fault && reason == 1 && oe == 0);
                if ($past(remaining > 1 && delay_left == 0 && !pc[6] && valid[pc[5:0]] && op == 1 && drive_violation))
                    assert(!running && fault && reason == 3 && oe == 0 && data == $past(data));
                if ($past(remaining > 1 && delay_left == 0 && !pc[6] && valid[pc[5:0]] && (op == 5 || op == 11) && (side_mask & pin_mask) == 0 && ins[7:0] != 0 && shift_violation))
                    assert(!running && fault && reason == 3 && oe == 0 && data == $past(data) && tx == $past(tx));
            end
        end
    end
end
