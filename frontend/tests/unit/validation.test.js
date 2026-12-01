import { describe, expect, it } from "vitest";
import { validateStockItem } from "../../src/validation";

function values(overrides = {}) {
  return {
    registrationNumber: "100470472",
    batch: " SV2207 ",
    expiryDate: "2027-08-01",
    quantity: "2",
    location: " Cozinha ",
    frequency: " De 5 em 5 dias ",
    notes: "",
    ...overrides,
  };
}

describe("validateStockItem", () => {
  it("monta o payload da API com os valores limpos", () => {
    const { errors, payload } = validateStockItem(values());

    expect(errors).toEqual({});
    expect(payload).toEqual({
      registration_number: "100470472",
      batch: "SV2207",
      expiry_date: "2027-08-01",
      quantity: 2,
      location: "Cozinha",
      frequency: "De 5 em 5 dias",
      notes: null,
    });
  });

  it("deixa a frequência opcional", () => {
    const { payload } = validateStockItem(values({ frequency: "  " }));

    expect(payload.frequency).toBeNull();
  });

  it("exige medicamento, lote, validade e local", () => {
    const { errors } = validateStockItem(
      values({
        registrationNumber: "",
        batch: " ",
        expiryDate: "",
        location: "",
      }),
    );

    expect(errors).toEqual({
      medication: "Selecione um medicamento.",
      batch: "Informe o lote.",
      expiryDate: "Informe a validade.",
      location: "Informe onde o remédio está guardado.",
    });
  });

  it.each(["0", "1000", "1.5", ""])("recusa a quantidade %s", (quantity) => {
    const { errors } = validateStockItem(values({ quantity }));

    expect(errors.quantity).toBe(
      "A quantidade deve ser um número inteiro de 1 a 999.",
    );
  });

  it("limita o tamanho dos textos", () => {
    const { errors } = validateStockItem(
      values({
        batch: "x".repeat(51),
        location: "x".repeat(61),
        frequency: "x".repeat(121),
        notes: "x".repeat(301),
      }),
    );

    expect(Object.keys(errors)).toEqual([
      "batch",
      "location",
      "frequency",
      "notes",
    ]);
  });
});
