`timescale 1ns/1ps
// Simulation-only functional model. Supply inputs are unsigned millivolt samples.
// A zero output under loss of Core supply represents logical reset only.
module ics55_por_precision_mv #(
    parameter integer CORE_UP_MV = 948,
    parameter integer CORE_DOWN_MV = 854,
    parameter integer IO_UP_MV = 2680,
    parameter integer IO_DOWN_MV = 2489,
    parameter integer RELEASE_NS = 9810
) (
    input wire [15:0] core_mv,
    input wire [15:0] io_mv,
    output wire rst_n
);
    reg core_ok = 0;
    reg io_ok = 0;

    always_latch begin
        if ((^core_mv === 1'bx) || core_mv <= CORE_DOWN_MV)
            core_ok <= 0;
        else if (core_mv >= CORE_UP_MV)
            core_ok <= 1;
    end
    always_latch begin
        if ((^io_mv === 1'bx) || io_mv <= IO_DOWN_MV)
            io_ok <= 0;
        else if (io_mv >= IO_UP_MV)
            io_ok <= 1;
    end

    // Inertial delay cancels a pending release on any qualifying brownout.
    assign #(RELEASE_NS, 0) rst_n = core_ok && io_ok;
endmodule
