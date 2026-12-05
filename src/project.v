// SPDX-License-Identifier: Apache-2.0
`default_nettype none
module tt_um_rv_crtl_edgeloom (
 input wire [7:0] ui_in, output wire [7:0] uo_out,
 input wire [7:0] uio_in, output wire [7:0] uio_out, output wire [7:0] uio_oe,
 input wire ena, clk, rst_n
);
 reg [31:0] mem [0:63];
 reg [63:0] valid;
 reg [7:0] host_meta, host_sync, pin_meta, pins;
 reg ack, running, done, fault;
 reg [5:0] addr;
 reg [2:0] nibs;
 reg [27:0] staging;
 reg [3:0] rd;
 reg [6:0] pc;
 reg [15:0] tx, rx, loops;
 reg [23:0] delay_left;
 reg [11:0] misses;
 reg [7:0] data, oe;
 // Host-owned contract. No instruction can modify these registers.
 reg [23:0] budget, remaining;
 reg [7:0] allowed, od_only;
 reg [35:0] guard_stage;
 reg [3:0] guard_nibs, reason;

 wire [31:0] ins = mem[pc[5:0]];
 wire [3:0] op = ins[31:28];
 wire [7:0] mask = ins[27:20];
 wire [7:0] value = ins[19:12];
 wire [2:0] pin = ins[27:25];
 wire [7:0] pin_mask = 8'b1 << pin;
 wire bit_out = ins[24] ? tx[15] : tx[0];
 wire [7:0] side_mask = ins[23:16];
 wire [7:0] side_value = ins[15:8];
 wire event_pending = host_sync[7] != ack;
 wire [2:0] cmd = host_sync[6:4];
 wire [3:0] nib = host_sync[3:0];
 wire [39:0] new_guard = {guard_stage,nib};
 wire [7:0] drive_data = (data&~mask)|(value&mask);
 wire [7:0] drive_oe = (oe&~mask)|(ins[11:4]&mask);
 wire [7:0] shift_data = (data&~(side_mask|pin_mask))|(side_value&side_mask)|((op==4'h5 && bit_out)?pin_mask:8'b0);
 wire [7:0] shift_oe = (op==4'hb)?((oe&~pin_mask)|(bit_out?8'b0:pin_mask)):oe;
 wire drive_violation = |(drive_oe & (~allowed | (drive_data & od_only)));
 wire shift_violation = |(shift_oe & (~allowed | (shift_data & od_only)));
 wire abort_now = event_pending && cmd == 3'd4;
 // Separate reset-dominant counter datapath. Preserve the synchronous
 // reset/START/ABORT priority and instruction occupancy of the baseline.
 wire delay_clear = !rst_n || !ena || abort_now ||
                    (event_pending && !running && cmd==3'd3);
 wire delay_deadline = remaining==0 ||
     (remaining==1 && (delay_left!=0 || pc[6] || !valid[pc[5:0]] || op!=0));
 reg [23:0] delay_progress;
 always @* begin
    delay_progress = delay_left;
    if (running && !delay_deadline) begin
        if (delay_left!=0) delay_progress = delay_left-1'b1;
        else if (!pc[6] && valid[pc[5:0]]) begin
            if (op==4'h2 && ins[23:0]!=0)
                delay_progress = ins[23:0]-1'b1;
            else if ((op==4'h5 || op==4'hb) &&
                     (side_mask&pin_mask)==0 && ins[7:0]!=0 && !shift_violation)
                delay_progress = {16'b0,ins[7:0]}-1'b1;
        end
    end
 end
 // Preserve the reset boundary through logic mapping. The clear mask
 // dominates any unknown feedback from the uninitialised counter.
 (* keep = "true" *) wire [23:0] delay_uncleared = delay_progress;
 always @(posedge clk)
    delay_left <= delay_uncleared & {24{!delay_clear}};
 // WAIT counter: isolated reset-dominant feedback, matching the delay
 // datapath. No opcode or cycle-timing changes.
 wire wait_match = (pins&mask)==(value&mask);
 wire wait_expired = misses==ins[11:0]-1'b1;
 wire wait_step = running && !delay_deadline && delay_left==0 &&
                  !pc[6] && valid[pc[5:0]] && op==4'h3 && ins[11:0]!=0;
 wire wait_clear = delay_clear || (wait_step && (wait_match || wait_expired));
 (* keep = "true" *) wire [11:0] wait_uncleared =
     wait_step ? (misses+12'd1) : misses;
 always @(posedge clk)
     misses <= wait_uncleared & {12{!wait_clear}};
 reg [3:0] read_nibble;
 always @* begin
  case (rd)
   4'd0: read_nibble=rx[3:0]; 4'd1: read_nibble=rx[7:4];
   4'd2: read_nibble=rx[11:8];4'd3: read_nibble=rx[15:12];
   4'd4: read_nibble=tx[3:0]; 4'd5: read_nibble=tx[7:4];
   4'd6: read_nibble=tx[11:8]; 4'd7: read_nibble=tx[15:12];
   4'd8: read_nibble=pc[3:0]; 4'd9: read_nibble={1'b0,pc[6:4]};
   4'd10: read_nibble=reason; default: read_nibble=4'b0;
  endcase
 end
 assign uo_out = {read_nibble,fault,done,running,ack};
 assign uio_out = data;
 assign uio_oe = (rst_n && ena && running) ? oe : 8'b0;
 always @(posedge clk) begin
  if (!rst_n || !ena) begin
   host_meta<=0;host_sync<=0;pin_meta<=0;pins<=0;
  end else begin
   host_meta<=ui_in;host_sync<=host_meta;pin_meta<=uio_in;pins<=pin_meta;
  end
 end
 always @(posedge clk) begin
  if (!rst_n || !ena) begin
   valid<=0;ack<=0;running<=0;done<=0;fault<=0;addr<=0;nibs<=0;staging<=0;rd<=0;
   pc<=0;tx<=0;rx<=0;loops<=0;data<=0;oe<=0;
   budget<=24'hffffff;remaining<=0;allowed<=8'hff;od_only<=0;guard_stage<=0;guard_nibs<=0;reason<=0;
  end else begin
   if (event_pending) begin
    ack<=host_sync[7];
    if (cmd==3'd5) rd<=nib;
    if (!running) begin
     case (cmd)
      3'd0: begin addr[3:0]<=nib;nibs<=0;staging<=0;end
      3'd1: begin
       nibs<=0;staging<=0;
       if (nib[3:2]==0) addr[5:4]<=nib[1:0]; else begin fault<=1;done<=0;reason<=5;end
      end
      3'd2: begin
       if (nibs==7) begin mem[addr]<={staging,nib};valid[addr]<=1;addr<=addr+1'b1;nibs<=0;staging<=0;end
       else begin staging<={staging[23:0],nib};nibs<=nibs+1'b1;end
      end
      3'd3: begin
       pc<={1'b0,addr};tx<=0;rx<=0;loops<=0;data<=0;oe<=0;
       done<=0;remaining<=budget;
       fault<=!valid[addr] || nibs!=0 || guard_nibs!=0 || budget==0;
       running<=valid[addr] && nibs==0 && guard_nibs==0 && budget!=0;
       reason<=(!valid[addr] || nibs!=0 || guard_nibs!=0 || budget==0)?4'd5:4'd0;
      end
      3'd6: begin valid<=0;addr<=0;nibs<=0;staging<=0;fault<=0;done<=0;
       budget<=24'hffffff;allowed<=8'hff;od_only<=0;guard_nibs<=0;guard_stage<=0;reason<=0;end
      3'd7: begin
       if (guard_nibs==9) begin
        budget<=new_guard[39:16];allowed<=new_guard[15:8];od_only<=new_guard[7:0];
        guard_nibs<=0;guard_stage<=0;
       end else begin guard_stage<={guard_stage[31:0],nib};guard_nibs<=guard_nibs+1'b1;end
      end
      default: begin end
     endcase
    end
   end
   if (abort_now) begin running<=0;done<=0;fault<=0;oe<=0;nibs<=0;staging<=0;guard_nibs<=0;guard_stage<=0;reason<=0;end
   else if (running) begin
    if (remaining!=0) remaining<=remaining-1'b1;
    // Terminal edge: only a valid HALT may finish at the budget boundary.
    if (remaining==0 || (remaining==1 && (delay_left!=0 || pc[6] || !valid[pc[5:0]] || op!=0))) begin
     running<=0;fault<=1;oe<=0;reason<=4;
    end else if (delay_left!=0) begin end // independent delay register below
    else if (pc[6] || !valid[pc[5:0]]) begin running<=0;fault<=1;oe<=0;reason<=1;end
    else begin
     // Default advance. Blocking operations override this assignment.
     pc<=pc+1'b1;
     case(op)
      4'h0: begin running<=0;done<=1;oe<=0;end
      4'h1: if (drive_violation) begin running<=0;fault<=1;oe<=0;reason<=3;end else begin data<=drive_data;oe<=drive_oe;end
      4'h2: if (ins[23:0]!=0) begin end
             else begin running<=0;fault<=1;oe<=0;reason<=1;end
      4'h3: begin
       if (ins[11:0]==0) begin running<=0;fault<=1;oe<=0;reason<=1;end
       else if (wait_match) begin end
       else if (wait_expired) begin running<=0;fault<=1;oe<=0;reason<=2;end
       else begin pc<=pc;end
      end
      4'h4: if (ins[27]) rx<=ins[15:0]; else tx<=ins[15:0];
      4'h5,4'hb: begin
       if ((side_mask&pin_mask)!=0 || ins[7:0]==0) begin running<=0;fault<=1;oe<=0;reason<=1;end
       else if (shift_violation) begin running<=0;fault<=1;oe<=0;reason<=3;end
       else begin
        data<=shift_data;oe<=shift_oe;
        tx<=ins[24] ? {tx[14:0],1'b0} : {1'b0,tx[15:1]};
       end
      end
      4'h6: rx<=ins[24] ? {rx[14:0],pins[pin]} : {pins[pin],rx[15:1]};
      4'h7: loops<=ins[15:0];
      4'h8: if (loops>1) begin loops<=loops-1'b1;pc<={1'b0,ins[5:0]};end else loops<=0;
      4'h9: pc<={1'b0,ins[5:0]};
      4'ha: if ((pins&mask)==(value&mask)) pc<={1'b0,ins[5:0]};
      4'hc: if ((rx[7:0]&mask)==(value&mask)) pc<={1'b0,ins[5:0]};
      default: begin running<=0;fault<=1;oe<=0;reason<=1;end
     endcase
    end
   end
  end
 end
endmodule
`default_nettype wire
