`timescale 1ns/1ps
// P3E integration approximation, TT 27 C. Not a statistical or slew model.
// The public reset pin is active low in the Core voltage domain.
module ics55_por_p3e_mv (
    input wire [15:0] core_mv, io_mv,
    output wire rst
);
    ics55_por_precision_mv #(
        .CORE_UP_MV(947), .CORE_DOWN_MV(854),
        .IO_UP_MV(2726), .IO_DOWN_MV(2536),
        .RELEASE_NS(9932)
    ) model (.core_mv(core_mv), .io_mv(io_mv), .rst_n(rst));
endmodule
