module maszyna_w_manual #(
    parameter WORD_WIDTH = 32,
    parameter ADDRESS_WIDTH = 16,
    parameter KOD_WIDTH = WORD_WIDTH - ADDRESS_WIDTH
) (
    input clk,
    input reset,
    input [31:0] signals,

    output [ADDRESS_WIDTH-1:0] L,
    output [WORD_WIDTH-1:0] I,
    output [WORD_WIDTH-1:0] Ak,
    output [ADDRESS_WIDTH-1:0] A,
    output [WORD_WIDTH-1:0] S,

    output [ADDRESS_WIDTH-1:0] magA,
    output [WORD_WIDTH-1:0] magS,

    output ZF,
    output ZAK,
    output [KOD_WIDTH-1:0] KOD,
    output [ADDRESS_WIDTH-1:0] ADRES

);
    // TODO: edge detection on signals

    maszyna_w_core2 #(
        .WORD_WIDTH(WORD_WIDTH),
        .ADDRESS_WIDTH(ADDRESS_WIDTH),
        .KOD_WIDTH(KOD_WIDTH)
    ) core (
        .clk(clk),
        .reset(reset),

        .signals(signals),
        .L(L),
        .I(I),
        .Ak(Ak),
        .A(A),
        .S(S),
        .magA(magA),
        .magS(magS),
        .ZF(ZF),
        .ZAK(ZAK),
        .KOD(KOD),
        .ADRES(ADRES)
    );

endmodule
