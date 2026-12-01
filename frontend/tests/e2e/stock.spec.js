import { expect, test } from "@playwright/test";

const MEDICAMENTO = "SINVASTATINA";

function uniqueBatch(prefix) {
  return `${prefix}-${Date.now()}`;
}

async function selecionarMedicamento(page, busca, nome) {
  await page.getByLabel("Medicamento").fill(busca);
  await page.getByRole("button", { name: "Buscar" }).click();
  await page.getByRole("button", { name: `Selecionar ${nome}` }).click();
}

async function cadastrar(page, { batch, expiryDate = "2030-01-31" }) {
  await selecionarMedicamento(page, "sinvastatina sandoz", MEDICAMENTO);
  await page.getByLabel("Lote", { exact: true }).fill(batch);
  await page.getByLabel("Validade").fill(expiryDate);
  await page.getByLabel("Onde está guardado").fill("Armário da cozinha");
  await page.getByRole("button", { name: "Adicionar ao estoque" }).click();
}

function itemDoLote(page, batch) {
  return page.getByRole("listitem").filter({ hasText: `Lote ${batch}` });
}

test.beforeEach(async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Carregando estoque...")).toBeHidden();
});

test("carrega a interface com o estoque da API", async ({ page }) => {
  await expect(page.getByRole("heading", { name: "HomeFarm" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Estoque" })).toBeVisible();
  await expect(page.getByRole("alert")).toBeHidden();
});

test("busca medicamento por nome e farmacêutica", async ({ page }) => {
  await page.getByLabel("Medicamento").fill("sinvastatina sandoz");
  await page.getByRole("button", { name: "Buscar" }).click();

  const resultados = page.getByRole("list", { name: "Resultados da busca" });
  await expect(resultados.getByRole("listitem")).toHaveCount(1);
  await expect(resultados).toContainText("SANDOZ DO BRASIL");
});

test("não permite selecionar medicamento com registro inativo", async ({
  page,
}) => {
  await page.getByLabel("Medicamento").fill("sinex");
  await page.getByRole("button", { name: "Buscar" }).click();

  await expect(page.getByText("Registro inativo").first()).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Selecionar SINEX AP" }),
  ).toHaveCount(0);
});

test("cadastra um item e ele continua no estoque após recarregar", async ({
  page,
}) => {
  const batch = uniqueBatch("E2E");
  await cadastrar(page, { batch });

  await expect(page.getByRole("status")).toHaveText(
    "Item adicionado ao estoque.",
  );
  await expect(itemDoLote(page, batch)).toBeVisible();

  await page.reload();
  await expect(itemDoLote(page, batch)).toBeVisible();
});

test("mostra erro ao cadastrar o mesmo lote duas vezes", async ({ page }) => {
  const batch = uniqueBatch("DUP");
  await cadastrar(page, { batch });
  await expect(itemDoLote(page, batch)).toBeVisible();

  await cadastrar(page, { batch });

  await expect(page.getByRole("alert")).toHaveText(
    "Este lote já está cadastrado para o medicamento",
  );
  await expect(itemDoLote(page, batch)).toHaveCount(1);
});

test("edita quantidade e frequência e a alteração persiste", async ({
  page,
}) => {
  const batch = uniqueBatch("EDT");
  await cadastrar(page, { batch });

  await page
    .getByRole("button", { name: `Editar ${MEDICAMENTO} lote ${batch}` })
    .click();
  await page.getByLabel("Quantidade").fill("4");
  await page
    .getByLabel("Frequência de uso (opcional)")
    .fill("Uma vez após o almoço");
  await page.getByRole("button", { name: "Salvar alterações" }).click();
  await expect(page.getByRole("status")).toHaveText("Item atualizado.");

  await page.reload();
  const item = itemDoLote(page, batch);
  await expect(item).toContainText("4 unidades");
  await expect(item).toContainText("Uso: Uma vez após o almoço");
});

test("item vencido aparece no filtro de vencidos", async ({ page }) => {
  const batch = uniqueBatch("VNC");
  await cadastrar(page, { batch, expiryDate: "2020-01-31" });

  await page.getByRole("button", { name: "Vencidos" }).click();

  await expect(itemDoLote(page, batch)).toContainText("Vencido há");
  await page.getByRole("button", { name: "Em dia" }).click();
  await expect(itemDoLote(page, batch)).toHaveCount(0);
});

test("remove um item e ele não volta após recarregar", async ({ page }) => {
  const batch = uniqueBatch("RMV");
  await cadastrar(page, { batch });
  await expect(itemDoLote(page, batch)).toBeVisible();

  await page
    .getByRole("button", { name: `Remover ${MEDICAMENTO} lote ${batch}` })
    .click();
  await expect(page.getByRole("status")).toHaveText(
    "Item removido do estoque.",
  );

  await page.reload();
  await expect(page.getByText("Carregando estoque...")).toBeHidden();
  await expect(itemDoLote(page, batch)).toHaveCount(0);
});
