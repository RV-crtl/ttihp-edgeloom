// Test exact functional models used by the official GL workflow.
module gate_cells;
  reg [3:0] a=0;
  reg [1:0] s=0;
  wire y;
  reg clk=0,d=0,rst=0;
  wire q;
  sg13cmos5l_mux4_1 m(.A0(a[0]),.A1(a[1]),.A2(a[2]),.A3(a[3]),.S0(s[0]),.S1(s[1]),.X(y));
  sg13cmos5l_dfrbpq_1 f(.D(d),.CLK(clk),.RESET_B(rst),.Q(q));
  integer i,j;
  initial begin
    for(i=0;i<16;i=i+1) for(j=0;j<4;j=j+1) begin
      a=i;s=j;#10;if(y!==a[j]) $fatal(1,"MUX4 %b %d got %b expected %b",a,j,y,a[j]);
    end
    rst=0;#10;clk=1;#10;clk=0;#10;
    if(q!==0)$fatal(1,"DFF reset Q=%b",q);
    rst=1;d=1;#10;clk=1;#10;if(q!==1)$fatal(1,"DFF one Q=%b",q);
    clk=0;d=0;#10;clk=1;#10;if(q!==0)$fatal(1,"DFF zero Q=%b",q);
    $display("PDK_CELL_PASS mux4=64 dff=3");
    $finish;
  end
endmodule
