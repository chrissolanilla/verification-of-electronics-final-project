`ifndef VERILATOR
module testbench;
  reg [4095:0] vcdfile;
  reg clock;
`else
module testbench(input clock, output reg genclock);
  initial genclock = 1;
`endif
  reg genclock = 1;
  reg [31:0] cycle = 0;
  reg [7:0] PI_data_in;
  reg [0:0] PI_rst_n;
  wire [0:0] PI_clk = clock;
  reg [31:0] PI_key;
  gate_props UUT (
    .data_in(PI_data_in),
    .rst_n(PI_rst_n),
    .clk(PI_clk),
    .key(PI_key)
  );
`ifndef VERILATOR
  initial begin
    if ($value$plusargs("vcd=%s", vcdfile)) begin
      $dumpfile(vcdfile);
      $dumpvars(0, testbench);
    end
    #5 clock = 0;
    while (genclock) begin
      #5 clock = 0;
      #5 clock = 1;
    end
  end
`endif
  initial begin
`ifndef VERILATOR
    #1;
`endif
    // UUT.$auto$async2sync.\cc:116:execute$102  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$108  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$114  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$120  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$90  = 1'b1;
    // UUT.$auto$async2sync.\cc:116:execute$96  = 1'b1;
    UUT.seen = 1'b0;
    UUT.u_gate.cnt = 8'b00000001;
    UUT.was_count = 8'b00000001;
    UUT.was_reset = 1'b0;
    UUT.was_unlocked = 1'b1;

    // state 0
    PI_data_in = 8'b00000000;
    PI_rst_n = 1'b1;
    PI_key = 32'b10100101101001010001001000110100;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_data_in <= 8'b00000000;
      PI_rst_n <= 1'b1;
      PI_key <= 32'b10100101101001010001001000110100;
    end

    // state 2
    if (cycle == 1) begin
      PI_data_in <= 8'b00000001;
      PI_rst_n <= 1'b0;
      PI_key <= 32'b00000000000000000000000000000000;
    end

    genclock <= cycle < 2;
    cycle <= cycle + 1;
  end
endmodule
