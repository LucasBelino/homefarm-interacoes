import { useState } from "react";
import { companyName, formatRegistration } from "../format";
import { searchMedications } from "../services/medications";

export function MedicationSearch({ onSelect, error }) {
  const [term, setTerm] = useState("");
  const [results, setResults] = useState(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");

  async function search() {
    const value = term.trim();
    setSearchError("");
    if (value.length < 2) {
      setSearchError("Digite pelo menos 2 letras para buscar.");
      return;
    }
    setSearching(true);
    try {
      setResults(await searchMedications(value));
    } catch (requestError) {
      setResults(null);
      setSearchError(requestError.message);
    } finally {
      setSearching(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter") {
      event.preventDefault();
      search();
    }
  }

  function select(medication) {
    onSelect(medication);
    setResults(null);
    setTerm("");
  }

  const message = searchError || error;

  return (
    <div className="space-y-2">
      <label htmlFor="medication-search" className="block text-sm font-medium">
        Medicamento
      </label>
      <div className="flex gap-2">
        <input
          id="medication-search"
          value={term}
          onChange={(event) => setTerm(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ex.: prednisona ems"
          aria-invalid={message ? "true" : "false"}
          aria-describedby={message ? "medication-error" : undefined}
          className="min-w-0 flex-1 rounded-md border border-stone-300 px-3 py-2"
        />
        <button
          type="button"
          onClick={search}
          disabled={searching}
          className="rounded-md border border-stone-300 px-3 py-2 text-sm font-medium hover:bg-stone-100 disabled:opacity-60"
        >
          {searching ? "Buscando..." : "Buscar"}
        </button>
      </div>
      {message && (
        <p id="medication-error" role="alert" className="text-sm text-red-700">
          {message}
        </p>
      )}
      {results && results.length === 0 && (
        <p className="text-sm text-stone-600">Nenhum medicamento encontrado.</p>
      )}
      {results && results.length > 0 && (
        <ul
          aria-label="Resultados da busca"
          className="max-h-64 divide-y divide-stone-200 overflow-y-auto rounded-md border border-stone-200"
        >
          {results.map((medication) => {
            const active = medication.registration_status === "Ativo";
            return (
              <li
                key={medication.registration_number}
                className="flex items-start justify-between gap-3 p-3"
              >
                <div className="min-w-0 text-sm">
                  <p className="text-xs font-medium tracking-wide text-teal-800 uppercase break-words">
                    {companyName(medication.company)}
                  </p>
                  <p className="font-medium break-words">{medication.name}</p>
                  <p className="text-stone-600 break-words">
                    {medication.active_ingredient ??
                      "Princípio ativo não informado"}
                  </p>
                  <p className="text-xs text-stone-500">
                    Registro{" "}
                    {formatRegistration(medication.registration_number)}
                  </p>
                </div>
                {active ? (
                  <button
                    type="button"
                    onClick={() => select(medication)}
                    aria-label={`Selecionar ${medication.name}`}
                    className="shrink-0 rounded-md bg-teal-700 px-3 py-1 text-sm text-white hover:bg-teal-800"
                  >
                    Selecionar
                  </button>
                ) : (
                  <span className="shrink-0 text-xs text-stone-500">
                    Registro inativo
                  </span>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
