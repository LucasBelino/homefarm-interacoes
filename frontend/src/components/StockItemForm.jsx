import { useEffect, useState } from "react";
import { companyName, formatRegistration } from "../format";
import { validateStockItem } from "../validation";
import { InteractionItem } from "./InteractionAlerts";
import { MedicationSearch } from "./MedicationSearch";

const EMPTY_VALUES = {
  batch: "",
  expiryDate: "",
  quantity: "1",
  location: "",
  frequency: "",
  notes: "",
};

function valuesFromItem(item) {
  if (!item) return EMPTY_VALUES;
  return {
    batch: item.batch,
    expiryDate: item.expiry_date,
    quantity: String(item.quantity),
    location: item.location,
    frequency: item.frequency ?? "",
    notes: item.notes ?? "",
  };
}

function medicationFromItem(item) {
  if (!item) return null;
  return {
    registration_number: item.registration_number,
    name: item.medication.name,
    active_ingredient: item.medication.active_ingredient,
    company: item.medication.company,
  };
}

function Field({ id, label, error, children }) {
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-sm font-medium">
        {label}
      </label>
      {children}
      {error && (
        <p id={`${id}-error`} role="alert" className="text-sm text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}

function inputProps(id, error) {
  return {
    id,
    "aria-invalid": error ? "true" : "false",
    "aria-describedby": error ? `${id}-error` : undefined,
    className: "w-full rounded-md border border-stone-300 px-3 py-2",
  };
}

export function StockItemForm({
  item,
  locations = [],
  onSubmit,
  onCancel,
  submitLabel = "Adicionar ao estoque",
  checkInteractions,
}) {
  const [medication, setMedication] = useState(medicationFromItem(item));
  const [values, setValues] = useState(valuesFromItem(item));
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState("");
  const [saving, setSaving] = useState(false);
  const [warnings, setWarnings] = useState([]);

  // ao escolher um remédio novo, confere se ele interage com o que já está em casa
  useEffect(() => {
    setWarnings([]);
    if (!checkInteractions || !medication) return;
    let active = true;
    checkInteractions(medication.registration_number)
      .then((result) => active && setWarnings(result))
      .catch(() => active && setWarnings([]));
    return () => {
      active = false;
    };
  }, [checkInteractions, medication]);

  function change(field) {
    return (event) =>
      setValues((current) => ({ ...current, [field]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const result = validateStockItem({
      ...values,
      registrationNumber: medication?.registration_number ?? "",
    });
    setErrors(result.errors);
    setSubmitError("");
    if (Object.keys(result.errors).length > 0) return;

    setSaving(true);
    try {
      await onSubmit(result.payload);
      if (!item) {
        setMedication(null);
        setValues(EMPTY_VALUES);
      }
    } catch (error) {
      setSubmitError(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="space-y-4">
      {medication ? (
        <div className="flex items-start justify-between gap-3 rounded-md bg-stone-100 p-3 text-sm">
          <div className="min-w-0">
            <p className="text-xs font-medium tracking-wide text-teal-800 uppercase break-words">
              {companyName(medication.company)}
            </p>
            <p className="font-medium break-words">{medication.name}</p>
            <p className="text-stone-600 break-words">
              {medication.active_ingredient}
            </p>
            <p className="text-xs text-stone-500">
              Registro {formatRegistration(medication.registration_number)}
            </p>
          </div>
          <button
            type="button"
            onClick={() => setMedication(null)}
            className="shrink-0 text-sm text-teal-800 underline"
          >
            Trocar
          </button>
        </div>
      ) : (
        <MedicationSearch onSelect={setMedication} error={errors.medication} />
      )}

      {warnings.length > 0 && (
        <div
          role="note"
          aria-label="Interações com o estoque"
          className="space-y-2 rounded-md border border-amber-200 bg-amber-50 p-3"
        >
          <p className="text-sm font-medium text-amber-900">
            Atenção: este remédio pode interagir com o que já está em casa.
          </p>
          <ul className="space-y-2">
            {warnings.map((alert) => (
              <InteractionItem
                key={`${alert.medication_b}-${alert.drug_a}-${alert.drug_b}`}
                alert={alert}
              />
            ))}
          </ul>
        </div>
      )}

      <div className="grid grid-cols-2 gap-3">
        <Field id="batch" label="Lote" error={errors.batch}>
          <input
            {...inputProps("batch", errors.batch)}
            value={values.batch}
            onChange={change("batch")}
          />
        </Field>
        <Field id="quantity" label="Quantidade" error={errors.quantity}>
          <input
            {...inputProps("quantity", errors.quantity)}
            type="number"
            min="1"
            max="999"
            value={values.quantity}
            onChange={change("quantity")}
          />
        </Field>
      </div>

      <Field id="expiry-date" label="Validade" error={errors.expiryDate}>
        <input
          {...inputProps("expiry-date", errors.expiryDate)}
          type="date"
          value={values.expiryDate}
          onChange={change("expiryDate")}
        />
      </Field>

      <Field id="location" label="Onde está guardado" error={errors.location}>
        <input
          {...inputProps("location", errors.location)}
          list="known-locations"
          placeholder="Ex.: armário da cozinha"
          value={values.location}
          onChange={change("location")}
        />
        <datalist id="known-locations">
          {locations.map((location) => (
            <option key={location} value={location} />
          ))}
        </datalist>
      </Field>

      <Field
        id="frequency"
        label="Frequência de uso (opcional)"
        error={errors.frequency}
      >
        <input
          {...inputProps("frequency", errors.frequency)}
          placeholder="Ex.: de 5 em 5 dias, uma vez após o almoço"
          value={values.frequency}
          onChange={change("frequency")}
        />
      </Field>

      <Field id="notes" label="Observação (opcional)" error={errors.notes}>
        <textarea
          {...inputProps("notes", errors.notes)}
          rows={2}
          value={values.notes}
          onChange={change("notes")}
        />
      </Field>

      {submitError && (
        <p role="alert" className="text-sm text-red-700">
          {submitError}
        </p>
      )}

      <div className="flex flex-wrap gap-2">
        <button
          type="submit"
          disabled={saving}
          className="rounded-md bg-teal-700 px-4 py-2 font-medium text-white hover:bg-teal-800 disabled:opacity-60"
        >
          {saving ? "Salvando..." : submitLabel}
        </button>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="rounded-md border border-stone-300 px-4 py-2 font-medium hover:bg-stone-100"
          >
            Cancelar
          </button>
        )}
      </div>
    </form>
  );
}
