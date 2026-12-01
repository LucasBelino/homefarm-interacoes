import {
  render,
  screen,
  waitForElementToBeRemoved,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App from "../../src/App";
import { API_URL } from "../../src/services/http";
import {
  INTERACAO_GRAVE,
  INTERACAO_PREVISTA,
  SINVASTATINA,
  stockItem,
} from "../fixtures";
import { jsonResponse } from "../helpers";

// As chamadas de /interacoes são respondidas à parte (por padrão, sem alertas),
// para não mudar a ordem das respostas esperadas pelos testes do estoque.
function mockFetch(...responses) {
  return mockFetchWithInteractions({}, ...responses);
}

function mockFetchWithInteractions({ stock = [], check = [] }, ...responses) {
  const fetchMock = vi.fn();
  for (const response of responses) {
    fetchMock.mockResolvedValueOnce(response);
  }
  vi.stubGlobal("fetch", (url, options) => {
    if (url.includes("/interacoes/verificar")) {
      return Promise.resolve(jsonResponse(check));
    }
    if (url.includes("/interacoes")) {
      return Promise.resolve(jsonResponse(stock));
    }
    return fetchMock(url, options);
  });
  return fetchMock;
}

async function renderApp() {
  render(<App />);
  await waitForElementToBeRemoved(() =>
    screen.queryByText("Carregando estoque..."),
  );
}

async function cadastrarSinvastatina(user) {
  await user.type(screen.getByLabelText("Medicamento"), "sinv{Enter}");
  await user.click(
    await screen.findByRole("button", { name: "Selecionar SINVASTATINA" }),
  );
  await user.type(screen.getByLabelText("Lote"), "SV2207");
  await user.type(screen.getByLabelText("Validade"), "2027-08-01");
  await user.type(screen.getByLabelText("Onde está guardado"), "Cozinha");
  await user.click(
    screen.getByRole("button", { name: "Adicionar ao estoque" }),
  );
}

describe("App", () => {
  it("mostra carregando enquanto busca o estoque", () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(() => new Promise(() => {})),
    );
    render(<App />);

    expect(screen.getByText("Carregando estoque...")).toBeInTheDocument();
  });

  it("mostra o estoque vazio vindo da API", async () => {
    const fetchMock = mockFetch(jsonResponse([]));
    await renderApp();

    expect(
      screen.getByText("Nenhum remédio neste filtro."),
    ).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(`${API_URL}/estoque`, undefined);
  });

  it("exibe os itens do estoque", async () => {
    mockFetch(
      jsonResponse([
        stockItem(),
        stockItem({
          id: 2,
          batch: "X1",
          status: "vencido",
          days_to_expiry: -5,
        }),
      ]),
    );
    await renderApp();

    expect(screen.getAllByRole("listitem")).toHaveLength(2);
    expect(screen.getByText("Vencido há 5 dias")).toBeInTheDocument();
  });

  it("mostra erro quando a API está fora do ar", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fail")));
    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Não foi possível conectar à API.",
    );
  });

  it("filtra o estoque pelo status na API", async () => {
    const user = userEvent.setup();
    const fetchMock = mockFetch(jsonResponse([stockItem()]), jsonResponse([]));
    await renderApp();

    await user.click(screen.getByRole("button", { name: "Vencidos" }));

    expect(
      await screen.findByText("Nenhum remédio neste filtro."),
    ).toBeInTheDocument();
    expect(fetchMock).toHaveBeenLastCalledWith(
      `${API_URL}/estoque?status=vencido`,
      undefined,
    );
  });

  it("cadastra um item e recarrega o estoque", async () => {
    const user = userEvent.setup();
    const fetchMock = mockFetch(
      jsonResponse([]),
      jsonResponse([SINVASTATINA]),
      jsonResponse(stockItem(), 201),
      jsonResponse([stockItem()]),
    );
    await renderApp();

    await cadastrarSinvastatina(user);

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Item adicionado ao estoque.",
    );
    expect(
      screen.getByText("Lote SV2207 · 2 unidades · Armário da cozinha"),
    ).toBeInTheDocument();
    const [, options] = fetchMock.mock.calls[2];
    expect(options.method).toBe("POST");
    expect(JSON.parse(options.body)).toMatchObject({
      registration_number: "100470472",
      batch: "SV2207",
      quantity: 1,
    });
  });

  it("mostra o erro de lote repetido sem perder os dados", async () => {
    const user = userEvent.setup();
    mockFetch(
      jsonResponse([stockItem()]),
      jsonResponse([SINVASTATINA]),
      jsonResponse(
        { detail: "Este lote já está cadastrado para o medicamento" },
        409,
      ),
    );
    await renderApp();

    await cadastrarSinvastatina(user);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Este lote já está cadastrado para o medicamento",
    );
    expect(screen.getByLabelText("Lote")).toHaveValue("SV2207");
  });

  it("edita um item enviando PUT", async () => {
    const user = userEvent.setup();
    const fetchMock = mockFetch(
      jsonResponse([stockItem()]),
      jsonResponse(stockItem({ quantity: 5 })),
      jsonResponse([stockItem({ quantity: 5 })]),
    );
    await renderApp();

    await user.click(
      screen.getByRole("button", { name: "Editar SINVASTATINA lote SV2207" }),
    );
    expect(
      screen.getByRole("heading", { name: "Editar item" }),
    ).toBeInTheDocument();
    await user.clear(screen.getByLabelText("Quantidade"));
    await user.type(screen.getByLabelText("Quantidade"), "5");
    await user.click(screen.getByRole("button", { name: "Salvar alterações" }));

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Item atualizado.",
    );
    expect(screen.getByText(/5 unidades/)).toBeInTheDocument();
    const [url, options] = fetchMock.mock.calls[1];
    expect(url).toBe(`${API_URL}/estoque/1`);
    expect(options.method).toBe("PUT");
    expect(
      screen.getByRole("heading", { name: "Novo item" }),
    ).toBeInTheDocument();
  });

  it("remove um item enviando DELETE", async () => {
    const user = userEvent.setup();
    const fetchMock = mockFetch(
      jsonResponse([stockItem()]),
      jsonResponse(null, 204),
      jsonResponse([]),
    );
    await renderApp();

    await user.click(
      screen.getByRole("button", { name: "Remover SINVASTATINA lote SV2207" }),
    );

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Item removido do estoque.",
    );
    expect(
      screen.getByText("Nenhum remédio neste filtro."),
    ).toBeInTheDocument();
    expect(fetchMock.mock.calls[1]).toEqual([
      `${API_URL}/estoque/1`,
      { method: "DELETE" },
    ]);
  });

  it("mantém o item e mostra o erro quando a remoção falha", async () => {
    const user = userEvent.setup();
    mockFetch(
      jsonResponse([stockItem()]),
      jsonResponse({ detail: "Item 1 não encontrado no estoque" }, 404),
    );
    await renderApp();

    await user.click(
      screen.getByRole("button", { name: "Remover SINVASTATINA lote SV2207" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Item 1 não encontrado no estoque",
    );
    expect(screen.getByText("SINVASTATINA")).toBeInTheDocument();
  });

  it("mostra as interações entre os remédios do estoque", async () => {
    mockFetchWithInteractions(
      { stock: [INTERACAO_GRAVE, INTERACAO_PREVISTA] },
      jsonResponse([stockItem()]),
    );
    const user = userEvent.setup();
    await renderApp();

    const aba = screen.getByRole("tab", { name: /Interações Medicamentosas/ });
    expect(aba).toHaveTextContent("2");
    await user.click(aba);

    const secao = await screen.findByRole("region", {
      name: "Interações entre os remédios de casa",
    });
    expect(secao).toHaveTextContent("2 combinações merecem atenção, 1 grave.");
    expect(secao).toHaveTextContent("sinvastatina + claritromicina");
    expect(secao).toHaveTextContent("Interação registrada em base científica.");
    expect(secao).toHaveTextContent(
      "Possível interação, prevista pelo modelo com 72% de confiança.",
    );
  });

  it("avisa a interação ao escolher um remédio no formulário", async () => {
    const user = userEvent.setup();
    mockFetchWithInteractions(
      { check: [INTERACAO_GRAVE] },
      jsonResponse([stockItem()]),
      jsonResponse([SINVASTATINA]),
    );
    await renderApp();

    await user.type(screen.getByLabelText("Medicamento"), "sinv{Enter}");
    await user.click(
      await screen.findByRole("button", { name: "Selecionar SINVASTATINA" }),
    );

    const aviso = await screen.findByRole("note", {
      name: "Interações com o estoque",
    });
    expect(aviso).toHaveTextContent(
      "Atenção: este remédio pode interagir com um remédio que você já tem em casa. Após adicioná-lo, consulte a aba Interações Medicamentosas.",
    );
    expect(aviso).not.toHaveTextContent("Grave");
  });

  it("mostra a aba de interações vazia quando não há interações", async () => {
    const user = userEvent.setup();
    mockFetch(jsonResponse([stockItem()]));
    await renderApp();

    await user.click(
      screen.getByRole("tab", { name: "Interações Medicamentosas" }),
    );

    expect(
      screen.getByText("Nenhuma interação entre os remédios de casa."),
    ).toBeInTheDocument();
    expect(screen.queryByText("SINVASTATINA")).not.toBeVisible();
  });
});
