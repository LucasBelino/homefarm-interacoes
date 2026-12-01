import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import {
  describeSource,
  InteractionAlerts,
} from "../../src/components/InteractionAlerts";
import { INTERACAO_GRAVE, INTERACAO_PREVISTA } from "../fixtures";

describe("InteractionAlerts", () => {
  it("avisa quando não há interações", () => {
    render(<InteractionAlerts alerts={[]} />);

    expect(
      screen.getByText("Nenhuma interação entre os remédios de casa."),
    ).toBeInTheDocument();
  });

  it("lista as interações com gravidade e remédios", () => {
    render(<InteractionAlerts alerts={[INTERACAO_GRAVE]} />);

    expect(
      screen.getByText("1 combinação merece atenção, 1 grave."),
    ).toBeInTheDocument();
    expect(screen.getByText("Grave")).toBeInTheDocument();
    expect(
      screen.getByText("sinvastatina + claritromicina"),
    ).toBeInTheDocument();
    expect(
      screen.getByText("SINVASTATINA ou ZOCOR com CLARITROMICINA"),
    ).toBeInTheDocument();
  });

  it("diferencia interação conhecida de prevista pelo modelo", () => {
    expect(describeSource(INTERACAO_GRAVE)).toBe(
      "Interação registrada em base científica.",
    );
    expect(describeSource(INTERACAO_PREVISTA)).toBe(
      "Possível interação, prevista pelo modelo com 72% de confiança.",
    );
  });
});
