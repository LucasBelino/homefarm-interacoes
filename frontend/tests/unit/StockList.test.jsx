import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { StockList } from "../../src/components/StockList";
import { stockItem } from "../fixtures";

describe("StockList", () => {
  it("mostra aviso quando não há itens", () => {
    render(<StockList items={[]} onEdit={vi.fn()} onRemove={vi.fn()} />);

    expect(
      screen.getByText("Nenhum remédio neste filtro."),
    ).toBeInTheDocument();
  });

  it("exibe os dados do item e a situação da validade", () => {
    render(
      <StockList
        items={[
          stockItem({ notes: "Tomar à noite", frequency: "De 5 em 5 dias" }),
        ]}
        onEdit={vi.fn()}
        onRemove={vi.fn()}
      />,
    );

    expect(screen.getByText("SINVASTATINA")).toBeInTheDocument();
    expect(
      screen.getByText("SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA"),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Lote SV2207 · 2 unidades · Armário da cozinha"),
    ).toBeInTheDocument();
    expect(screen.getByText("Vence em 245 dias")).toBeInTheDocument();
    expect(screen.getByText("Validade 01/08/2027")).toBeInTheDocument();
    expect(screen.getByText("Tomar à noite")).toBeInTheDocument();
    expect(screen.getByText("Uso: De 5 em 5 dias")).toBeInTheDocument();
  });

  it("usa singular para uma unidade e mostra item vencido", () => {
    render(
      <StockList
        items={[
          stockItem({ quantity: 1, status: "vencido", days_to_expiry: -3 }),
        ]}
        onEdit={vi.fn()}
        onRemove={vi.fn()}
      />,
    );

    expect(screen.getByText(/1 unidade ·/)).toBeInTheDocument();
    expect(screen.getByText("Vencido há 3 dias")).toBeInTheDocument();
  });

  it("chama onEdit e onRemove com o item", async () => {
    const user = userEvent.setup();
    const onEdit = vi.fn();
    const onRemove = vi.fn();
    const item = stockItem();
    render(<StockList items={[item]} onEdit={onEdit} onRemove={onRemove} />);

    await user.click(
      screen.getByRole("button", { name: "Editar SINVASTATINA lote SV2207" }),
    );
    await user.click(
      screen.getByRole("button", { name: "Remover SINVASTATINA lote SV2207" }),
    );

    expect(onEdit).toHaveBeenCalledWith(item);
    expect(onRemove).toHaveBeenCalledWith(item);
  });
});
