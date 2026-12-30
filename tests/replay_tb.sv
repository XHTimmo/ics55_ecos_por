`timescale 1ps/1ps
module replay_tb;
    reg clk=0, raw=1;
    wire reset_n;
    por_sync dut(.clk(clk),.por_n(raw),.reset_n(reset_n));
    integer fd,n,k,observed=0;
    time t;
    reg [4095:0] path;
    always #10000 clk=~clk;
    initial begin
        if (!$value$plusargs("stimulus=%s",path)) $fatal(1,"stimulus required");
        fd=$fopen(path,"r");
        if (!fd) $fatal(1,"cannot open stimulus");
        #1; raw=0;
        for(k=0;k<5;k=k+1) begin
            n=$fscanf(fd,"%d",t);
            if (n!=1 || t<=$time) $fatal(1,"invalid transition %d",k);
            #(t-$time); raw=~raw;
        end
        #100000;
        if (observed!=3 || !reset_n) $fatal(1,"missing release");
        $display("PASS %0s",path); $finish;
    end
    always @(negedge raw) begin
        #1; if(reset_n!==0) $fatal(1,"asynchronous reset failed");
    end
    always @(posedge raw) if($time>1) begin
        @(posedge clk); #1; if(reset_n!==0) $fatal(1,"early release");
        @(posedge clk); #1; if(reset_n!==1) $fatal(1,"late release");
        observed=observed+1;
    end
endmodule
