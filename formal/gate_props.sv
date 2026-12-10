// Full default-configuration contract. No input assumptions or reset restriction.
module gate_props (
    input logic clk, rst_n,
    input logic [31:0] key,
    input logic [7:0] data_in
);
    localparam logic [31:0] EXPECTED_KEY = 32'hA5A5_1234;
    logic unlocked;
    logic [7:0] data_out, access_count;
    secure_gate u_gate (.*);
    always @(*) begin
`ifndef P3_ONLY
        p1_no_backdoor: assert (!unlocked || key == EXPECTED_KEY);
        p2_no_leak: assert (key == EXPECTED_KEY || data_out == 0);
        correct_key_grants: assert (key != EXPECTED_KEY || unlocked);
        correct_key_forwards: assert (key != EXPECTED_KEY || data_out == data_in);
`endif
    end
    logic seen = 0;
    logic was_unlocked, was_reset;
    logic [7:0] was_count;
    always @(posedge clk) begin
        seen <= 1;
        was_unlocked <= unlocked;
        was_reset <= !rst_n;
        was_count <= access_count;
        if (seen && !was_reset && !was_unlocked)
            p3_locked_hold: assert (access_count == was_count);
`ifndef P3_ONLY
        if (seen && was_reset)
            reset_priority: assert (access_count == 0);
        if (seen && !was_reset && was_unlocked)
            // Eight-bit expression: conditional on provisional modulo interpretation.
            exact_increment: assert (access_count == ((was_count + 8'd1) & 8'hFF));
        cover_match: cover (rst_n && key == EXPECTED_KEY && data_in != 0);
        cover_wrong: cover (rst_n && key != EXPECTED_KEY && data_in != 0);
        cover_increment: cover (seen && !was_reset && was_unlocked && was_count == 1 && access_count == 2);
        cover_hold: cover (seen && !was_reset && !was_unlocked && was_count != 0 && access_count == was_count);
        cover_reset_priority: cover (seen && was_reset && was_unlocked && was_count != 0 && access_count == 0);
        cover_wrap: cover (seen && !was_reset && was_unlocked && was_count == 255 && access_count == 0);
`endif
    end
endmodule
