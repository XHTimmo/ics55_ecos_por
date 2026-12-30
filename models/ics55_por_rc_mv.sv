`timescale 1ns/1ps
// Nominal simulation abstraction. Physical rst is active low in the Core domain.
module ics55_por_rc_mv (
    input wire [15:0] core_mv, io_mv,
    output wire rst
);
    ics55_por_precision_mv #(
        .CORE_UP_MV(940), .CORE_DOWN_MV(844),
        .IO_UP_MV(2699), .IO_DOWN_MV(2532),
        .RELEASE_NS(9810)
    ) model (.core_mv(core_mv), .io_mv(io_mv), .rst_n(rst));
endmodule
