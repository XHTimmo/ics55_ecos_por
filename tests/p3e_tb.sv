`timescale 1ns/1ps
module p3e_tb;
    reg [15:0] core_mv = 0, io_mv = 0;
    reg clk = 0;
    wire rst, reset_n;
`ifdef R5
    localparam UP_C=954, DOWN_C=837, UP_I=2723, DOWN_I=2471, DELAY=9931;
    ics55_por_p3dr5_mv dut(.*);
`else
    localparam UP_C=947, DOWN_C=854, UP_I=2726, DOWN_I=2536, DELAY=9932;
    ics55_por_p3e_mv dut(.*);
`endif
    por_sync sync(.clk(clk), .por_n(rst), .reset_n(reset_n));
    task automatic expect_reset(input bit raw, input bit synced);
        #1;
        if ({rst,reset_n} !== {raw,synced}) $fatal(1, "P3E reset at %t", $time);
    endtask
    task automatic tick;
        #5 clk = 1; #5 clk = 0;
    endtask
    integer i;
    initial begin
        tick(); expect_reset(0,0);
        for (i=0; i<4; i=i+1) begin
            core_mv=0; io_mv=0; #10;
            if (i%2) core_mv=1200; else io_mv=3300;
            #11000; expect_reset(0,0);
            core_mv=UP_C; io_mv=UP_I; #9000;
            if (i%2) core_mv=DOWN_C; else io_mv=DOWN_I;
            #1200; expect_reset(0,0);
            core_mv=1200; io_mv=3300;
            #(DELAY-2); expect_reset(0,0); #2; expect_reset(1,0);
            tick(); expect_reset(1,0); tick(); expect_reset(1,1);
            core_mv=DOWN_C+1; io_mv=DOWN_I+1; expect_reset(1,1);
            case (i)
                0: core_mv=DOWN_C;
                1: io_mv=DOWN_I;
                2: begin core_mv=400; io_mv=1200; end
                3: io_mv=16'hxxxx;
            endcase
            expect_reset(0,0);
        end
        $display("PASS release (%0d ns), cancellation, hysteresis, asynchronous reset and stopped clock",DELAY);
        $finish;
    end
endmodule
