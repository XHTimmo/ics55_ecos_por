`timescale 1ns/1ps
module por_mv_tb;
    reg [15:0] core_mv = 0, io_mv = 0;
    wire rst_n;
    ics55_por_precision_mv dut(.*);
    task automatic check_level(input bit expected);
        #1;
        if (rst_n !== expected)
            $fatal(1, "t=%t Core=%d IO=%d expected=%b actual=%b", $time, core_mv, io_mv, expected, rst_n);
    endtask
    initial begin
        check_level(0);
        core_mv = 1200;
        #12000; check_level(0);
        io_mv = 3300;
        #9808; check_level(0);
        #1; check_level(1);
        core_mv = 890; io_mv = 2600;
        check_level(1);
        core_mv = 854; check_level(0);
        core_mv = 900; #12000; check_level(0);
        core_mv = 948; #5000; io_mv = 2489; check_level(0);
        io_mv = 2680; #5000; check_level(0);
        #4810; check_level(1);
        io_mv = 0; core_mv = 0; check_level(0);
        io_mv = 3300; #12000; check_level(0);
        core_mv = 1200; #9811; check_level(1);
        core_mv = 'x; check_level(0);
        $display("POR behavioral checks passed");
        $finish;
    end
endmodule
