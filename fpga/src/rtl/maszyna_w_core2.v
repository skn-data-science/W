module maszyna_w_core2 #(
    parameter WORD_WIDTH = 32,
    parameter ADDRESS_WIDTH = 16,
    parameter KOD_WIDTH = WORD_WIDTH - ADDRESS_WIDTH
) (
    input clk,
    input reset,

    input [31:0] signals,

    output reg [ADDRESS_WIDTH-1:0] L,
    output reg [WORD_WIDTH-1:0] I,
    output reg [WORD_WIDTH-1:0] Ak,
    output reg [ADDRESS_WIDTH-1:0] A,
    output reg [WORD_WIDTH-1:0] S,

    output [ADDRESS_WIDTH-1:0] magA,
    output [WORD_WIDTH-1:0] magS,
    output [WORD_WIDTH-1:0] magAk,

    output ZF,
    output ZAK,
    output [KOD_WIDTH-1:0] KOD,
    output [ADDRESS_WIDTH-1:0] ADRES

);
    reg [WORD_WIDTH-1:0] memory [0:2**ADDRESS_WIDTH-1];

    assign ZF = Ak[WORD_WIDTH-1];
    assign ZAK = Ak == 0;
    assign KOD = I[KOD_WIDTH-1:0];
    assign ADRES = I[WORD_WIDTH-1:KOD_WIDTH];

    // Signals mapping (can be reordered)
    wire dod, ode, wweak, wyak;
    assign {dod, ode, wweak, wyak} = signals[3:0];

    wire wei, wyad;
    assign {wei, wyad} = signals[5:4];

    wire wel, wyl, il;
    assign {wel, wyl, il} = signals[8:6];

    wire pisz, czyt, wes, wys, wea;
    assign {pisz, czyt, wes, wys, wea} = signals[13:9];

    wire przep, weja;
    assign {przep, weja} = signals[15:14];

    // Sum-on-wire approach on magA
    assign magA[ADDRESS_WIDTH-1:0] = (
        ({ADDRESS_WIDTH {wyl}} & L) |
        ({ADDRESS_WIDTH {wyad}} & ADRES)
    );

    // Sum-on-wire approach on magS
    assign magS[WORD_WIDTH-1:0] = (
        ({WORD_WIDTH {wys}} & S) |
        ({WORD_WIDTH {wyak}} & Ak)
    );

    assign magAk[WORD_WIDTH-1:0] = (
        ({WORD_WIDTH {weja}} & magS)
    );

    always @(posedge clk or posedge reset)
    begin:pos_clk_rst_proc
        if(reset)
            begin:reset_proc
                L <= {ADDRESS_WIDTH {1'b0}};
                I <= {WORD_WIDTH {1'b0}};
                Ak <= {WORD_WIDTH {1'b0}};
                A <= {ADDRESS_WIDTH {1'b0}};
                S <= {WORD_WIDTH {1'b0}};
            end//:reset_proc
        else
            begin:machine_cycle_proc
                if(czyt)
                    S <= memory[A];

                if(pisz)
                    memory[A] <= S;

                if(wea)
                    A <= magA;
                if(wel)
                    L <= magA;

                if(wes)
                    S <= magS;
                if(wei)
                    I <= magS;

                if(il)
                    L <= L + 1;

                if(wweak)
                begin:ak_write_proc
                    if(przep)
                        Ak <= magAk;
                    else if(dod)
                        Ak <= Ak + magAk;
                    else if(ode)
                        Ak <= Ak - magAk;
                    else
                        Ak <= {WORD_WIDTH {1'b0}};
                end//:ak_write_proc

            end//:machine_cycle_proc
    end//:pos_clk_rst_proc

endmodule
