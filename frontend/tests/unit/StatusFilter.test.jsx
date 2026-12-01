import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { StatusFilter } from "../../src/components/StatusFilter";

describe("StatusFilter", () => {
  it("marca o filtro selecionado", () => {
    render(<StatusFilter value="vencendo" onChange={vi.fn()} />);

    expect(screen.getByRole("button", { name: "Vencendo" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    expect(screen.getByRole("button", { name: "Todos" })).toHaveAttribute(
      "aria-pressed",
      "false",
    );
  });

  it("avisa qual status foi escolhido", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<StatusFilter value="" onChange={onChange} />);

    await user.click(screen.getByRole("button", { name: "Vencidos" }));

    expect(onChange).toHaveBeenCalledWith("vencido");
  });
});
