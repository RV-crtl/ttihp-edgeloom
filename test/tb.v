`default_nettype none
`timescale 1ns/1ps
module tb;
 reg clk=0, rst_n=0, ena=1;
 reg [7:0] ui_in=0, uio_in=0;
 wire [7:0] uo_out;
 wire [7:0] uio_out;
 wire [7:0] uio_oe;
 // Procedural monitor of the external output net. Avoid VPI alias collapse in Icarus.
 reg [7:0] observed_data;
 always @* observed_data = uio_out;
 tt_um_rv_crtl_edgeloom user_project(
  .clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in), .uio_in(uio_in),
  .uo_out(uo_out), .uio_out(uio_out), .uio_oe(uio_oe)
 );
 initial begin $dumpfile("tb.fst"); $dumpvars(0,tb); end
endmodule
`default_nettype wire
