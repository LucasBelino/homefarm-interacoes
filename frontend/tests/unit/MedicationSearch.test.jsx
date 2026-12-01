import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { MedicationSearch } from "../../src/components/MedicationSearch";
import { SINEX, SINVASTATINA } from "../fixtures";
import { jsonResponse } from "../helpers";

describe("MedicationSearch", () => {
  it("pede pelo menos duas letras sem chamar a API", async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    render(<MedicationSearch onSelect={vi.fn()} />);

    await user.type(screen.getByLabelText("Medicamento"), "s");
    await user.click(screen.getByRole("button", { name: "Buscar" }));

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Digite pelo menos 2 letras para buscar.",
    );
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("lista os resultados e só permite selecionar registro ativo", async () => {
    const user = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse([SINVASTATINA, SINEX])),
    );
    const onSelect = vi.fn();
    render(<MedicationSearch onSelect={onSelect} />);

    await user.type(screen.getByLabelText("Medicamento"), "sin{Enter}");

    expect(await screen.findByText("SINEX AP")).toBeInTheDocument();
    expect(
      screen.getAllByText("SANDOZ DO BRASIL INDÚSTRIA FARMACÊUTICA LTDA"),
    ).toHaveLength(2);
    expect(screen.getByText("Registro inativo")).toBeInTheDocument();
    expect(screen.getByText("Registro 1.0047.0472")).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Selecionar SINEX AP" }),
    ).not.toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Selecionar SINVASTATINA" }),
    );
    expect(onSelect).toHaveBeenCalledWith(SINVASTATINA);
  });

  it("avisa quando nada é encontrado", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse([])));
    render(<MedicationSearch onSelect={vi.fn()} />);

    await user.type(screen.getByLabelText("Medicamento"), "xyz");
    await user.click(screen.getByRole("button", { name: "Buscar" }));

    expect(
      await screen.findByText("Nenhum medicamento encontrado."),
    ).toBeInTheDocument();
  });

  it("mostra o erro quando a API não responde", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fail")));
    render(<MedicationSearch onSelect={vi.fn()} />);

    await user.type(screen.getByLabelText("Medicamento"), "sin");
    await user.click(screen.getByRole("button", { name: "Buscar" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Não foi possível conectar à API.",
    );
  });
});
