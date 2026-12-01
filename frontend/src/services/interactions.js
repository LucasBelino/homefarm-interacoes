import { request } from "./http";

export function listInteractions() {
  return request(
    "/interacoes",
    undefined,
    "Erro ao conferir as interações do estoque.",
  );
}

export function checkMedication(registrationNumber) {
  const params = new URLSearchParams({ registro: registrationNumber });
  return request(
    `/interacoes/verificar?${params}`,
    undefined,
    "Erro ao conferir as interações do medicamento.",
  );
}
