`timescale 1ns/1ps
module sync_tb;
    reg clk=0, run=1, por_n=1;
    wire reset_n;
    por_sync dut(.*);
    always #10 if(run) clk=~clk;
    task automatic expect_reset(input bit level);
        #0.05;
        if (reset_n !== level) $fatal(1,"reset mismatch at %t",$time);
    endtask
    integer k;
    initial begin
        #1; por_n=0; expect_reset(0);
        for(k=0;k<128;k=k+1) begin
            @(negedge clk); #(0.125 + (k%80)*0.25);
            por_n=1; expect_reset(0);
            @(posedge clk); expect_reset(0);
            if (k%3==0) begin
                #3; por_n=0; expect_reset(0); #1; por_n=1;
                @(posedge clk); expect_reset(0);
            end
            @(posedge clk); expect_reset(1);
            #3; por_n=0; expect_reset(0);
        end
        @(negedge clk); run=0; #5; por_n=1; #120; expect_reset(0);
        run=1; @(posedge clk); expect_reset(0); @(posedge clk); expect_reset(1);
        run=0; #23; por_n=0; expect_reset(0);
        $display("PASS 128 reset sequences and stopped clock"); $finish;
    end
    initial #20000 $fatal(1,"timeout");
endmodule
