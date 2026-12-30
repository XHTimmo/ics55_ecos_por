// c=Core, io=IO, g=common ground. rst is active low.
module por_top (inout wire c, io, g, input wire clk, output wire reset_n);
    wire raw_n;
    ics55_por_rc u_por (.c(c),.io(io),.g(g),.rst(raw_n));
    por_sync u_sync (.clk(clk),.por_n(raw_n),.reset_n(reset_n));
endmodule
