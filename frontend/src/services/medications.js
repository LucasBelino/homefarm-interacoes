import { request } from "./http";

export function searchMedications(term) {
  const params = new URLSearchParams({ busca: term });
  return request(
    `/medicamentos?${params}`,
    undefined,
    "Erro ao buscar medicamentos.",
  );
}

export function getMedication(registrationNumber) {
  return request(
    `/medicamentos/${registrationNumber}`,
    undefined,
    "Erro ao carregar o medicamento.",
  );
}
