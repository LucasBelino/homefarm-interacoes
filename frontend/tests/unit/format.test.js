import { describe, expect, it } from "vitest";
import {
  companyName,
  describeExpiry,
  formatDate,
  formatRegistration,
} from "../../src/format";

describe("formatDate", () => {
  it("converte a data da API para dd/mm/aaaa", () => {
    expect(formatDate("2027-08-01")).toBe("01/08/2027");
  });
});

describe("describeExpiry", () => {
  it.each([
    [-40, "Vencido há 40 dias"],
    [-1, "Venceu ontem"],
    [0, "Vence hoje"],
    [1, "Vence amanhã"],
    [11, "Vence em 11 dias"],
  ])("descreve %i dias", (days, text) => {
    expect(describeExpiry(days)).toBe(text);
  });
});

describe("companyName", () => {
  it("remove o CNPJ do nome da farmacêutica", () => {
    expect(companyName("61286647000116 - SANDOZ DO BRASIL LTDA")).toBe(
      "SANDOZ DO BRASIL LTDA",
    );
  });

  it("avisa quando a farmacêutica não foi informada", () => {
    expect(companyName(null)).toBe("Farmacêutica não informada");
  });
});

describe("formatRegistration", () => {
  it("formata o registro como aparece na embalagem", () => {
    expect(formatRegistration("102351206")).toBe("1.0235.1206");
  });

  it("mantém registros fora do padrão", () => {
    expect(formatRegistration("12345")).toBe("12345");
  });
});
