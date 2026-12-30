`timescale 1ns/1ps
module integration_tb;
    reg [15:0] core_mv=0, io_mv=0;
    reg clk=0;
    wire rst, reset_n;
    ics55_por_rc_mv analog_dut(.*);
    por_sync digital_dut(.clk(clk),.por_n(rst),.reset_n(reset_n));
    always #10 clk=~clk;
    task automatic check(input bit a,input bit b);
        #1;
        if ({rst,reset_n}!=={a,b}) $fatal(1,"t=%t unexpected reset",$time);
    endtask
    integer i;
    initial begin
        // A clock edge establishes the synchronizer state when raw starts low.
        @(posedge clk); check(0,0);
        for(i=0;i<16;i=i+1) begin
            core_mv=0; io_mv=0; check(0,0);
            if(i%2==0) core_mv=1200; else io_mv=3300;
            #10000; check(0,0);
            core_mv=940; io_mv=2699; #5000; check(0,0);
            if(i%2==0) io_mv=2532; else core_mv=844;
            check(0,0); #2; io_mv=3300;core_mv=1200;
            #9808; check(0,0); #2; check(1,0);
            repeat(2) @(posedge clk); check(1,1);
            io_mv=2600; core_mv=900; check(1,1);
            if (i%2==0) core_mv=844; else io_mv=2532;
            check(0,0);
        end
        $display("PASS P2 integration, 16 power sequences"); $finish;
    end
endmodule
