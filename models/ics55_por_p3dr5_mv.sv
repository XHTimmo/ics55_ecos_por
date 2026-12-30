`timescale 1ns/1ps
// P3D-R5 nominal schematic integration approximation. This model omits PEX.
module ics55_por_p3dr5_mv (
    input wire [15:0] core_mv, io_mv,
    output wire rst
);
    ics55_por_precision_mv #(
        .CORE_UP_MV(954), .CORE_DOWN_MV(837),
        .IO_UP_MV(2723), .IO_DOWN_MV(2471),
        .RELEASE_NS(9931)
    ) model (.core_mv(core_mv), .io_mv(io_mv), .rst_n(rst));
endmodule
