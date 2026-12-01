import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { StockItemForm } from "../../src/components/StockItemForm";
import { SINVASTATINA, stockItem } from "../fixtures";
import { jsonResponse } from "../helpers";

async function selecionarSinvastatina(user) {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(jsonResponse([SINVASTATINA])),
  );
  await user.type(screen.getByLabelText("Medicamento"), "sinv{Enter}");
  await user.click(
    await screen.findByRole("button", { name: "Selecionar SINVASTATINA" }),
  );
}

async function preencher(user) {
  await user.type(screen.getByLabelText("Lote"), "SV2207");
  await user.clear(screen.getByLabelText("Quantidade"));
  await user.type(screen.getByLabelText("Quantidade"), "2");
  await user.type(screen.getByLabelText("Validade"), "2027-08-01");
  await user.type(screen.getByLabelText("Onde está guardado"), "Cozinha");
  await user.type(
    screen.getByLabelText("Frequência de uso (opcional)"),
    "Uma vez após o almoço",
  );
}

describe("StockItemForm", () => {
  it("mostra os erros e não envia com campos vazios", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<StockItemForm onSubmit={onSubmit} />);

    await user.click(
      screen.getByRole("button", { name: "Adicionar ao estoque" }),
    );

    expect(screen.getByText("Selecione um medicamento.")).toBeInTheDocument();
    expect(screen.getByText("Informe o lote.")).toBeInTheDocument();
    expect(screen.getByText("Informe a validade.")).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("envia o payload e limpa o formulário", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<StockItemForm onSubmit={onSubmit} />);

    await selecionarSinvastatina(user);
    await preencher(user);
    await user.click(
      screen.getByRole("button", { name: "Adicionar ao estoque" }),
    );

    expect(onSubmit).toHaveBeenCalledWith({
      registration_number: "100470472",
      batch: "SV2207",
      expiry_date: "2027-08-01",
      quantity: 2,
      location: "Cozinha",
      frequency: "Uma vez após o almoço",
      notes: null,
    });
    await waitFor(() => expect(screen.getByLabelText("Lote")).toHaveValue(""));
    expect(screen.getByLabelText("Medicamento")).toBeInTheDocument();
  });

  it("mantém os dados e mostra o erro devolvido pela API", async () => {
    const user = userEvent.setup();
    const onSubmit = vi
      .fn()
      .mockRejectedValue(
        new Error("Este lote já está cadastrado para o medicamento"),
      );
    render(<StockItemForm onSubmit={onSubmit} />);

    await selecionarSinvastatina(user);
    await preencher(user);
    await user.click(
      screen.getByRole("button", { name: "Adicionar ao estoque" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Este lote já está cadastrado para o medicamento",
    );
    expect(screen.getByLabelText("Lote")).toHaveValue("SV2207");
  });

  it("desabilita o botão enquanto salva", async () => {
    const user = userEvent.setup();
    let finish;
    const onSubmit = vi.fn(
      () =>
        new Promise((resolve) => {
          finish = resolve;
        }),
    );
    render(<StockItemForm onSubmit={onSubmit} />);
    await selecionarSinvastatina(user);
    await preencher(user);

    await user.click(
      screen.getByRole("button", { name: "Adicionar ao estoque" }),
    );

    expect(screen.getByRole("button", { name: "Salvando..." })).toBeDisabled();
    finish();
    expect(
      await screen.findByRole("button", { name: "Adicionar ao estoque" }),
    ).toBeEnabled();
  });

  it("preenche os campos na edição e permite cancelar", async () => {
    const user = userEvent.setup();
    const onCancel = vi.fn();
    render(
      <StockItemForm
        item={stockItem({
          notes: "Tomar à noite",
          frequency: "De 8 em 8 horas",
        })}
        submitLabel="Salvar alterações"
        onSubmit={vi.fn()}
        onCancel={onCancel}
      />,
    );

    expect(screen.getByText("SINVASTATINA")).toBeInTheDocument();
    expect(screen.getByLabelText("Lote")).toHaveValue("SV2207");
    expect(screen.getByLabelText("Validade")).toHaveValue("2027-08-01");
    expect(screen.getByLabelText("Frequência de uso (opcional)")).toHaveValue(
      "De 8 em 8 horas",
    );
    expect(screen.getByLabelText("Observação (opcional)")).toHaveValue(
      "Tomar à noite",
    );

    await user.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(onCancel).toHaveBeenCalledOnce();
  });

  it("permite trocar o medicamento selecionado", async () => {
    const user = userEvent.setup();
    render(<StockItemForm item={stockItem()} onSubmit={vi.fn()} />);

    await user.click(screen.getByRole("button", { name: "Trocar" }));

    expect(screen.getByLabelText("Medicamento")).toBeInTheDocument();
  });
});
