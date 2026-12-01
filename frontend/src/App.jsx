import { useCallback, useEffect, useState } from "react";
import { InteractionAlerts } from "./components/InteractionAlerts";
import { StatusFilter } from "./components/StatusFilter";
import { StockItemForm } from "./components/StockItemForm";
import { StockList } from "./components/StockList";
import { TabNav } from "./components/TabNav";
import { checkMedication, listInteractions } from "./services/interactions";
import {
  createStockItem,
  deleteStockItem,
  listStockItems,
  updateStockItem,
} from "./services/stockItems";

export default function App() {
  const [items, setItems] = useState([]);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [actionError, setActionError] = useState("");
  const [message, setMessage] = useState("");
  const [editingItem, setEditingItem] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [tab, setTab] = useState("estoque");

  const loadItems = useCallback(async () => {
    setLoadError("");
    try {
      setItems(await listStockItems(status));
    } catch (error) {
      setLoadError(error.message);
    } finally {
      setLoading(false);
    }
    // a conferência de interações é complementar: se falhar, o estoque segue
    try {
      setAlerts(await listInteractions());
    } catch {
      setAlerts([]);
    }
  }, [status]);

  useEffect(() => {
    setLoading(true);
    loadItems();
  }, [loadItems]);

  async function addItem(payload) {
    await createStockItem(payload);
    setMessage("Item adicionado ao estoque.");
    await loadItems();
  }

  async function saveItem(payload) {
    await updateStockItem(editingItem.id, payload);
    setEditingItem(null);
    setMessage("Item atualizado.");
    await loadItems();
  }

  async function removeItem(item) {
    setActionError("");
    setMessage("");
    try {
      await deleteStockItem(item.id);
    } catch (error) {
      setActionError(error.message);
      return;
    }
    if (editingItem?.id === item.id) {
      setEditingItem(null);
    }
    setMessage("Item removido do estoque.");
    await loadItems();
  }

  function startEditing(item) {
    setMessage("");
    setEditingItem(item);
  }

  const locations = [...new Set(items.map((item) => item.location))].sort();
  const hasSerious = alerts.some((alert) => alert.severity === "Grave");
  const tabs = [
    { value: "estoque", label: "Estoque" },
    {
      value: "interacoes",
      label: "Interações Medicamentosas",
      badge: alerts.length,
      badgeClass: hasSerious
        ? "bg-red-100 text-red-800"
        : "bg-amber-100 text-amber-900",
    },
  ];

  return (
    <div className="min-h-screen bg-stone-50 text-stone-900">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto max-w-5xl px-4 py-5">
          <h1 className="text-2xl font-semibold">HomeFarm</h1>
          <p className="text-sm text-stone-600">
            Os remédios de casa, com validade e registro conferidos na base da
            Anvisa.
          </p>
        </div>
        <div className="mx-auto max-w-5xl px-4">
          <TabNav tabs={tabs} value={tab} onChange={setTab} />
        </div>
      </header>

      {tab === "interacoes" && (
        <main
          id="painel-interacoes"
          role="tabpanel"
          aria-labelledby="tab-interacoes"
          className="mx-auto max-w-5xl px-4 py-6"
        >
          <InteractionAlerts alerts={alerts} />
        </main>
      )}

      <main
        id="painel-estoque"
        role="tabpanel"
        aria-labelledby="tab-estoque"
        hidden={tab !== "estoque"}
        className={`mx-auto max-w-5xl gap-6 px-4 py-6 md:grid-cols-[22rem_1fr] ${
          tab === "estoque" ? "grid" : "hidden"
        }`}
      >
        <section
          aria-labelledby="form-heading"
          className="h-fit min-w-0 space-y-4 rounded-lg border border-stone-200 bg-white p-4"
        >
          <h2 id="form-heading" className="text-lg font-semibold">
            {editingItem ? "Editar item" : "Novo item"}
          </h2>
          {editingItem ? (
            <StockItemForm
              key={editingItem.id}
              item={editingItem}
              locations={locations}
              submitLabel="Salvar alterações"
              onSubmit={saveItem}
              onCancel={() => setEditingItem(null)}
            />
          ) : (
            <StockItemForm
              key="novo"
              locations={locations}
              onSubmit={addItem}
              checkInteractions={checkMedication}
            />
          )}
        </section>

        <section aria-labelledby="stock-heading" className="min-w-0 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 id="stock-heading" className="text-lg font-semibold">
              Estoque
            </h2>
            <StatusFilter value={status} onChange={setStatus} />
          </div>

          {message && (
            <p
              role="status"
              className="rounded-md bg-emerald-50 px-3 py-2 text-sm text-emerald-900"
            >
              {message}
            </p>
          )}
          {actionError && (
            <p role="alert" className="text-sm text-red-700">
              {actionError}
            </p>
          )}

          {loading && <p className="text-stone-600">Carregando estoque...</p>}
          {!loading && loadError && (
            <p role="alert" className="text-red-700">
              {loadError}
            </p>
          )}
          {!loading && !loadError && (
            <StockList
              items={items}
              onEdit={startEditing}
              onRemove={removeItem}
            />
          )}
        </section>
      </main>
    </div>
  );
}
