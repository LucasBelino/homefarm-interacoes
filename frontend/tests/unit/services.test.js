import { describe, expect, it, vi } from "vitest";
import { API_URL } from "../../src/services/http";
import {
  checkMedication,
  listInteractions,
} from "../../src/services/interactions";
import {
  getMedication,
  searchMedications,
} from "../../src/services/medications";
import {
  createStockItem,
  deleteStockItem,
  getStockItem,
  listStockItems,
  updateStockItem,
} from "../../src/services/stockItems";
import { jsonResponse } from "../helpers";

function mockFetch(response) {
  const fetchMock = vi.fn().mockResolvedValue(response);
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

const PAYLOAD = {
  registration_number: "100470472",
  batch: "SV2207",
  expiry_date: "2027-08-01",
  quantity: 2,
  location: "Cozinha",
  frequency: "Uma vez após o almoço",
  notes: null,
};

const JSON_HEADERS = { "Content-Type": "application/json" };

describe("services/medications", () => {
  it("busca medicamentos pelo termo", async () => {
    const fetchMock = mockFetch(jsonResponse([]));

    await searchMedications("dipirona sódica");

    expect(fetchMock).toHaveBeenCalledWith(
      `${API_URL}/medicamentos?busca=dipirona+s%C3%B3dica`,
      undefined,
    );
  });

  it("busca um medicamento pelo registro", async () => {
    const fetchMock = mockFetch(jsonResponse({ name: "SINVASTATINA" }));

    await expect(getMedication("100470472")).resolves.toEqual({
      name: "SINVASTATINA",
    });
    expect(fetchMock).toHaveBeenCalledWith(
      `${API_URL}/medicamentos/100470472`,
      undefined,
    );
  });
});

describe("services/stockItems", () => {
  it("lista o estoque sem filtro", async () => {
    const fetchMock = mockFetch(jsonResponse([]));

    await listStockItems();

    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque`, undefined);
  });

  it("lista o estoque filtrando pelo status", async () => {
    const fetchMock = mockFetch(jsonResponse([]));

    await listStockItems("vencido");

    expect(fetchMock).toHaveBeenCalledWith(
      `${API_URL}/estoque?status=vencido`,
      undefined,
    );
  });

  it("busca um item pelo id", async () => {
    const fetchMock = mockFetch(jsonResponse({ id: 3 }));

    await getStockItem(3);

    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque/3`, undefined);
  });

  it("cadastra com POST", async () => {
    const fetchMock = mockFetch(jsonResponse({ id: 1 }, 201));

    await createStockItem(PAYLOAD);

    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque`, {
      method: "POST",
      headers: JSON_HEADERS,
      body: JSON.stringify(PAYLOAD),
    });
  });

  it("atualiza com PUT", async () => {
    const fetchMock = mockFetch(jsonResponse({ id: 1 }));

    await updateStockItem(1, PAYLOAD);

    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque/1`, {
      method: "PUT",
      headers: JSON_HEADERS,
      body: JSON.stringify(PAYLOAD),
    });
  });

  it("remove com DELETE e não lê corpo no 204", async () => {
    const fetchMock = mockFetch(jsonResponse(null, 204));

    await expect(deleteStockItem(1)).resolves.toBeNull();
    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque/1`, {
      method: "DELETE",
    });
  });
});

describe("tratamento de erros", () => {
  it("avisa quando a API está fora do ar", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fail")));

    await expect(listStockItems()).rejects.toThrow(
      "Não foi possível conectar à API.",
    );
  });

  it("mostra a mensagem enviada pela API", async () => {
    mockFetch(
      jsonResponse(
        { detail: "Este lote já está cadastrado para o medicamento" },
        409,
      ),
    );

    await expect(createStockItem(PAYLOAD)).rejects.toThrow(
      "Este lote já está cadastrado para o medicamento",
    );
  });

  it("usa a mensagem padrão quando o erro não traz texto", async () => {
    mockFetch(jsonResponse({ detail: [{ msg: "invalid" }] }, 422));

    await expect(createStockItem(PAYLOAD)).rejects.toThrow(
      "Erro ao cadastrar o item.",
    );
  });
});

describe("services/interactions", () => {
  it("lista as interações do estoque", async () => {
    const fetchMock = mockFetch(jsonResponse([]));

    await listInteractions();

    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/interacoes`, undefined);
  });

  it("confere um medicamento pelo registro", async () => {
    const fetchMock = mockFetch(jsonResponse([]));

    await checkMedication("100470472");

    expect(fetchMock).toHaveBeenCalledWith(
      `${API_URL}/interacoes/verificar?registro=100470472`,
      undefined,
    );
  });
});
