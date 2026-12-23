// Form to create a new pipeline or edit an existing one.
import { useState } from "react";

const EMPTY = { name: "", source: "", target: "", schedule: "daily", owner: "" };

export default function PipelineForm({ initial, onSave, onCancel }) {
  const [form, setForm] = useState(
    initial
      ? {
          name: initial.name,
          source: initial.source,
          target: initial.target,
          schedule: initial.schedule,
          owner: initial.owner,
        }
      : EMPTY
  );

  function update(field) {
    return (e) => setForm({ ...form, [field]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault(); // do not reload the page
    const ok = await onSave(form);
    if (ok && !initial) setForm(EMPTY); // clear the form after a creation
  }

  return (
    <form onSubmit={handleSubmit}>
      <label>Name<input value={form.name} onChange={update("name")} required placeholder="sales_daily_load" /></label>
      <label>Source<input value={form.source} onChange={update("source")} required placeholder="MySQL" /></label>
      <label>Target<input value={form.target} onChange={update("target")} required placeholder="Snowflake" /></label>
      <label>
        Schedule
        <select value={form.schedule} onChange={update("schedule")}>
          <option value="hourly">hourly</option>
          <option value="daily">daily</option>
          <option value="weekly">weekly</option>
          <option value="monthly">monthly</option>
        </select>
      </label>
      <label>Owner<input value={form.owner} onChange={update("owner")} required placeholder="Data Team" /></label>
      <div className="form-actions">
        <button type="submit">{initial ? "Save changes" : "Add pipeline"}</button>
        {initial && <button type="button" className="secondary" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  );
}
