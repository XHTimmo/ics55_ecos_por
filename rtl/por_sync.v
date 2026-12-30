// One instance per destination clock. Keep both flops on the same reset tree.
module por_sync (
    input wire clk,
    input wire por_n,
    output wire reset_n
);
    (* ASYNC_REG = "TRUE" *) reg [1:0] stages;
    always @(posedge clk or negedge por_n) begin
        if (!por_n) stages <= 2'b00;
        else stages <= {stages[0],1'b1};
    end
    assign reset_n = stages[1];
endmodule
