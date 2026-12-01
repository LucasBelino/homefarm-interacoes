import { request, sendJson } from "./http";

export function listStockItems(status = "") {
  const query = status ? `?${new URLSearchParams({ status })}` : "";
  return request(`/estoque${query}`, undefined, "Erro ao carregar o estoque.");
}

export function getStockItem(id) {
  return request(`/estoque/${id}`, undefined, "Erro ao carregar o item.");
}

export function createStockItem(data) {
  return request(
    "/estoque",
    sendJson("POST", data),
    "Erro ao cadastrar o item.",
  );
}

export function updateStockItem(id, data) {
  return request(
    `/estoque/${id}`,
    sendJson("PUT", data),
    "Erro ao atualizar o item.",
  );
}

export function deleteStockItem(id) {
  return request(
    `/estoque/${id}`,
    { method: "DELETE" },
    "Erro ao remover o item.",
  );
}
