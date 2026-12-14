import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PageHeader } from "../components/Layout";
import { Modal, Skeleton, EmptyState } from "../components/ui";
import { cementApi } from "../api/endpoints";
import { useToast } from "../stores/toast";

export function PlantWarehousePage() {
  const qc = useQueryClient();
  const push = useToast((s) => s.push);
  const [openPlant, setOpenPlant] = useState(false);
  const [openWarehouse, setOpenWarehouse] = useState(false);
  const [plantForm, setPlantForm] = useState({ name: "", location: "", latitude: 22.3072, longitude: 73.1812, available_stock_mt: 10000, production_capacity_mt: 3000, dispatch_capacity_mt: 2000, cement_grades: "OPC 43, PPC" });
  const [warehouseForm, setWarehouseForm] = useState({ name: "", location: "", latitude: 23.0225, longitude: 72.5714, storage_capacity_mt: 10000, current_inventory_mt: 4000, demand_mt: 800, reorder_threshold_mt: 1500 });
  const plants = useQuery({ queryKey: ["cement-plants"], queryFn: cementApi.plants });
  const warehouses = useQuery({ queryKey: ["cement-warehouses"], queryFn: cementApi.warehouses });
  const createPlant = useMutation({ mutationFn: () => cementApi.createPlant(plantForm), onSuccess: () => { push("Plant created", "success"); setOpenPlant(false); qc.invalidateQueries({ queryKey: ["cement-plants"] }); } });
  const createWarehouse = useMutation({ mutationFn: () => cementApi.createWarehouse(warehouseForm), onSuccess: () => { push("Warehouse created", "success"); setOpenWarehouse(false); qc.invalidateQueries({ queryKey: ["cement-warehouses"] }); } });
  const deletePlant = useMutation({ mutationFn: (id: number) => cementApi.deletePlant(id), onSuccess: () => qc.invalidateQueries({ queryKey: ["cement-plants"] }), onError: (e: any) => push(e.message, "error") });
  const deleteWarehouse = useMutation({ mutationFn: (id: number) => cementApi.deleteWarehouse(id), onSuccess: () => qc.invalidateQueries({ queryKey: ["cement-warehouses"] }), onError: (e: any) => push(e.message, "error") });
  return (
    <div>
      <PageHeader title="Plants & Warehouses" subtitle="Gujarat cement network · synthetic demonstration data" actions={<div className="flex gap-2"><button className="btn-ghost" onClick={() => setOpenWarehouse(true)}>+ Warehouse</button><button className="btn-primary" onClick={() => setOpenPlant(true)}>+ Plant</button></div>} />
      <div className="grid grid-cols-1 gap-5 p-6 lg:grid-cols-2">
        <section className="card p-5">
          <h2 className="mb-4 text-sm font-semibold">Cement plants</h2>
          {plants.isLoading ? <Skeleton className="h-32" /> : (plants.data || []).map((p) => (
            <div key={p.id} className="mb-3 border-b border-ink-100 pb-3 last:border-0">
              <div className="flex justify-between"><div className="font-medium">{p.name}</div><button className="text-xs text-red-600" onClick={() => { if (window.confirm(`Delete ${p.name}?`)) deletePlant.mutate(p.id); }}>Delete</button></div>
              <div className="text-sm text-ink-500">{p.location}</div>
              <div className="mt-2 grid grid-cols-3 gap-2 text-xs text-ink-500">
                <span>Stock <b className="text-ink-900">{p.available_stock_mt.toLocaleString()} MT</b></span>
                <span>Production <b className="text-ink-900">{p.production_capacity_mt.toLocaleString()} MT/day</b></span>
                <span>Grades <b className="text-ink-900">{p.cement_grades}</b></span>
              </div>
            </div>
          ))}
        </section>
        <section className="card p-5">
          <h2 className="mb-4 text-sm font-semibold">Warehouses</h2>
          {warehouses.isLoading ? <Skeleton className="h-32" /> : (warehouses.data || []).map((w) => (
            <div key={w.id} className="mb-3 border-b border-ink-100 pb-3 last:border-0">
              <div className="flex justify-between"><div className="font-medium">{w.name}</div><button className="text-xs text-red-600" onClick={() => { if (window.confirm(`Delete ${w.name}?`)) deleteWarehouse.mutate(w.id); }}>Delete</button></div>
              <div className="text-sm text-ink-500">{w.location}</div>
              <div className="mt-2 grid grid-cols-3 gap-2 text-xs text-ink-500">
                <span>Inventory <b className="text-ink-900">{w.current_inventory_mt.toLocaleString()} MT</b></span>
                <span>Demand <b className="text-ink-900">{w.demand_mt.toLocaleString()} MT/day</b></span>
                <span>Reorder <b className="text-ink-900">{w.reorder_threshold_mt.toLocaleString()} MT</b></span>
              </div>
              <Modal open={openPlant} onClose={() => setOpenPlant(false)} title="New cement plant">
                <div className="grid grid-cols-2 gap-3">
                  <div className="col-span-2"><label className="label">Name</label><input className="input" value={plantForm.name} onChange={(e) => setPlantForm({ ...plantForm, name: e.target.value })} /></div>
                  <div className="col-span-2"><label className="label">Location</label><input className="input" value={plantForm.location} onChange={(e) => setPlantForm({ ...plantForm, location: e.target.value })} /></div>
                  <div><label className="label">Latitude</label><input className="input" type="number" value={plantForm.latitude} onChange={(e) => setPlantForm({ ...plantForm, latitude: Number(e.target.value) })} /></div>
                  <div><label className="label">Longitude</label><input className="input" type="number" value={plantForm.longitude} onChange={(e) => setPlantForm({ ...plantForm, longitude: Number(e.target.value) })} /></div>
                </div>
                <div className="mt-4 flex justify-end gap-2"><button className="btn-ghost" onClick={() => setOpenPlant(false)}>Cancel</button><button className="btn-primary" disabled={!plantForm.name || createPlant.isPending} onClick={() => createPlant.mutate()}>Create</button></div>
              </Modal>
              <Modal open={openWarehouse} onClose={() => setOpenWarehouse(false)} title="New warehouse">
                <div className="grid grid-cols-2 gap-3">
                  <div className="col-span-2"><label className="label">Name</label><input className="input" value={warehouseForm.name} onChange={(e) => setWarehouseForm({ ...warehouseForm, name: e.target.value })} /></div>
                  <div className="col-span-2"><label className="label">Location</label><input className="input" value={warehouseForm.location} onChange={(e) => setWarehouseForm({ ...warehouseForm, location: e.target.value })} /></div>
                  <div><label className="label">Latitude</label><input className="input" type="number" value={warehouseForm.latitude} onChange={(e) => setWarehouseForm({ ...warehouseForm, latitude: Number(e.target.value) })} /></div>
                  <div><label className="label">Longitude</label><input className="input" type="number" value={warehouseForm.longitude} onChange={(e) => setWarehouseForm({ ...warehouseForm, longitude: Number(e.target.value) })} /></div>
                </div>
                <div className="mt-4 flex justify-end gap-2"><button className="btn-ghost" onClick={() => setOpenWarehouse(false)}>Cancel</button><button className="btn-primary" disabled={!warehouseForm.name || createWarehouse.isPending} onClick={() => createWarehouse.mutate()}>Create</button></div>
              </Modal>
            </div>
          ))}
        </section>
      </div>
    </div>
  );
}

export function DispatchesPage() {
  const qc = useQueryClient();
  const push = useToast((s) => s.push);
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const plants = useQuery({ queryKey: ["cement-plants"], queryFn: cementApi.plants });
  const warehouses = useQuery({ queryKey: ["cement-warehouses"], queryFn: cementApi.warehouses });
  const dispatches = useQuery({ queryKey: ["dispatches", status, search], queryFn: () => cementApi.dispatches({ status, search }) });
  const [form, setForm] = useState({ plant_id: 1, warehouse_id: 1, cement_grade: "OPC 43", quantity_mt: 300, transportation_mode: "ROAD", priority: "NORMAL", planned_dispatch_date: "2026-12-15", expected_delivery_date: "2026-12-17", actual_delivery_date: null as string | null, status: "PENDING", notes: "" });
  const set = (k: string, v: any) => setForm((f) => ({ ...f, [k]: v }));
  const mutation = useMutation({
    mutationFn: () => editingId === null
      ? cementApi.createDispatch(form)
      : cementApi.updateDispatch(editingId, form),
    onSuccess: () => {
      push(editingId === null ? "Dispatch created" : "Dispatch updated", "success");
      setOpen(false);
      setEditingId(null);
      qc.invalidateQueries({ queryKey: ["dispatches"] });
    },
    onError: (e: any) => push(e.message, "error"),
  });
  const remove = useMutation({
    mutationFn: (id: number) => cementApi.deleteDispatch(id),
    onSuccess: () => { push("Dispatch deleted", "success"); qc.invalidateQueries({ queryKey: ["dispatches"] }); },
  });
  const detail = useQuery({
    queryKey: ["dispatch-detail", selectedId],
    queryFn: () => cementApi.getDispatch(selectedId!),
    enabled: selectedId !== null,
  });
  const openNewDispatch = () => {
    setEditingId(null);
    setForm({
      plant_id: plants.data?.[0]?.id ?? 1,
      warehouse_id: warehouses.data?.[0]?.id ?? 1,
      cement_grade: "OPC 43",
      quantity_mt: 300,
      transportation_mode: "ROAD",
      priority: "NORMAL",
      planned_dispatch_date: "2026-12-15",
      expected_delivery_date: "2026-12-17",
      actual_delivery_date: null,
      status: "PENDING",
      notes: "",
    });
    setOpen(true);
  };
  const openEditDispatch = (dispatch: any) => {
    setEditingId(dispatch.id);
    setForm({
      plant_id: dispatch.plant_id,
      warehouse_id: dispatch.warehouse_id,
      cement_grade: dispatch.cement_grade,
      quantity_mt: dispatch.quantity_mt,
      transportation_mode: dispatch.transportation_mode,
      priority: dispatch.priority,
      planned_dispatch_date: String(dispatch.planned_dispatch_date).slice(0, 10),
      expected_delivery_date: String(dispatch.expected_delivery_date).slice(0, 10),
      actual_delivery_date: dispatch.actual_delivery_date ? String(dispatch.actual_delivery_date).slice(0, 10) : null,
      status: dispatch.status,
      notes: dispatch.notes || "",
    });
    setOpen(true);
  };
  return (
    <div>
      <PageHeader title="Dispatch Management" subtitle="Create and track cement dispatch orders" actions={<button className="btn-primary" onClick={openNewDispatch}>+ New Dispatch</button>} />
      <div className="p-6">
        <div className="mb-4 flex gap-3">
          <input className="input max-w-xs" placeholder="Search dispatch ID" value={search} onChange={(e) => setSearch(e.target.value)} />
          <select className="input max-w-[180px]" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>{["PENDING","PLANNED","IN TRANSIT","DELIVERED","DELAYED","CANCELLED"].map((s) => <option key={s}>{s}</option>)}
          </select>
        </div>
        <div className="card overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-ink-200 bg-ink-50 text-xs uppercase text-ink-500"><tr><th className="px-4 py-3">Dispatch</th><th>Grade</th><th>Quantity</th><th>Mode</th><th>Status</th><th>Planned</th><th></th></tr></thead>
            <tbody>{dispatches.isLoading ? <tr><td className="p-4" colSpan={7}><Skeleton className="h-28" /></td></tr> : (dispatches.data?.items || []).map((d: any) => (
              <tr key={d.id} className="border-b border-ink-100"><td className="px-4 py-3 font-medium"><button className="text-brand-700 hover:underline" onClick={() => setSelectedId(d.id)}>{d.dispatch_number}</button></td><td>{d.cement_grade}</td><td>{d.quantity_mt} MT</td><td>{d.transportation_mode}</td><td><span className="badge bg-brand-50 text-brand-700">{d.status}</span></td><td>{d.planned_dispatch_date}</td><td className="pr-4"><div className="flex items-center gap-3"><button className="text-xs text-brand-700" onClick={() => openEditDispatch(d)}>Edit</button><button className="text-xs text-red-600" onClick={() => remove.mutate(d.id)}>Delete</button></div></td></tr>
            ))}</tbody>
          </table>
          {!dispatches.isLoading && !(dispatches.data?.items || []).length && <EmptyState title="No dispatches" hint="Create a dispatch to begin." />}
        </div>
      </div>
      <Modal open={open} onClose={() => { setOpen(false); setEditingId(null); }} title={editingId === null ? "New cement dispatch" : "Edit cement dispatch"}>
        <div className="grid grid-cols-2 gap-3">
          <div><label className="label">Plant</label><select className="input" value={form.plant_id} onChange={(e) => set("plant_id", Number(e.target.value))}>{(plants.data || []).map((p: any) => <option key={p.id} value={p.id}>{p.name}</option>)}</select></div>
          <div><label className="label">Warehouse</label><select className="input" value={form.warehouse_id} onChange={(e) => set("warehouse_id", Number(e.target.value))}>{(warehouses.data || []).map((w: any) => <option key={w.id} value={w.id}>{w.name}</option>)}</select></div>
          <div><label className="label">Cement grade</label><select className="input" value={form.cement_grade} onChange={(e) => set("cement_grade", e.target.value)}>{["OPC 43","OPC 53","PPC","PSC"].map((g) => <option key={g}>{g}</option>)}</select></div>
          <div><label className="label">Quantity (MT)</label><input className="input" type="number" value={form.quantity_mt} onChange={(e) => set("quantity_mt", Number(e.target.value))} /></div>
          <div><label className="label">Mode</label><select className="input" value={form.transportation_mode} onChange={(e) => set("transportation_mode", e.target.value)}>{["ROAD","RAIL","MULTIMODAL"].map((m) => <option key={m}>{m}</option>)}</select></div>
          <div><label className="label">Priority</label><select className="input" value={form.priority} onChange={(e) => set("priority", e.target.value)}>{["LOW","NORMAL","HIGH","URGENT"].map((p) => <option key={p}>{p}</option>)}</select></div>
          <div><label className="label">Status</label><select className="input" value={form.status} onChange={(e) => set("status", e.target.value)}>{["PENDING","PLANNED","IN TRANSIT","DELIVERED","DELAYED","CANCELLED"].map((s) => <option key={s}>{s}</option>)}</select></div>
          <div><label className="label">Planned dispatch</label><input className="input" type="date" value={form.planned_dispatch_date} onChange={(e) => set("planned_dispatch_date", e.target.value)} /></div>
          <div><label className="label">Expected delivery</label><input className="input" type="date" value={form.expected_delivery_date} onChange={(e) => set("expected_delivery_date", e.target.value)} /></div>
          <div><label className="label">Actual delivery</label><input className="input" type="date" value={form.actual_delivery_date || ""} onChange={(e) => set("actual_delivery_date", e.target.value || null)} /></div>
          <div className="col-span-2"><label className="label">Notes</label><input className="input" value={form.notes} onChange={(e) => set("notes", e.target.value)} /></div>
        </div>
        <div className="mt-4 flex justify-end gap-2"><button className="btn-ghost" onClick={() => { setOpen(false); setEditingId(null); }}>Cancel</button><button className="btn-primary" onClick={() => mutation.mutate()} disabled={mutation.isPending}>{editingId === null ? "Create dispatch" : "Save changes"}</button></div>
      </Modal>
      <Modal open={selectedId !== null} onClose={() => setSelectedId(null)} title="Dispatch details">
        {detail.isLoading ? <Skeleton className="h-32" /> : detail.data ? (
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div><dt className="text-ink-400">Dispatch ID</dt><dd className="font-medium">{detail.data.dispatch_number}</dd></div>
            <div><dt className="text-ink-400">Status</dt><dd className="font-medium">{detail.data.status}</dd></div>
            <div><dt className="text-ink-400">Plant</dt><dd>#{detail.data.plant_id}</dd></div>
            <div><dt className="text-ink-400">Warehouse</dt><dd>#{detail.data.warehouse_id}</dd></div>
            <div><dt className="text-ink-400">Grade</dt><dd>{detail.data.cement_grade}</dd></div>
            <div><dt className="text-ink-400">Quantity</dt><dd>{detail.data.quantity_mt} MT</dd></div>
            <div><dt className="text-ink-400">Mode</dt><dd>{detail.data.transportation_mode}</dd></div>
            <div><dt className="text-ink-400">Priority</dt><dd>{detail.data.priority}</dd></div>
          </dl>
        ) : <EmptyState title="Dispatch unavailable" hint="The selected record could not be loaded." />}
      </Modal>
    </div>
  );
}

export function ComparisonPage() {
  const dispatches = useQuery({ queryKey: ["dispatches"], queryFn: () => cementApi.dispatches({ page_size: 200 }) });
  const [id, setId] = useState<number | undefined>();
  const result = useQuery({ queryKey: ["comparison", id], queryFn: () => cementApi.compare(id!), enabled: !!id });
  const r = result.data;
  return (
    <div>
      <PageHeader title="Road vs Rail Comparison" subtitle="Illustrative estimates with configurable assumptions" />
      <div className="p-6">
        <select className="input mb-5 max-w-md" value={id || ""} onChange={(e) => setId(Number(e.target.value))}><option value="">Select a dispatch</option>{(dispatches.data?.items || []).map((d: any) => <option key={d.id} value={d.id}>{d.dispatch_number} · {d.quantity_mt} MT</option>)}</select>
        {!r ? <EmptyState title="Select a dispatch" hint="Road and rail alternatives will be calculated." /> : (
          <div>
            <div className="mb-4 text-xs text-ink-500">{r.assumption}</div>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {[r.road, r.rail].map((mode: any) => (
                <div key={mode.mode} className={`card p-5 ${r.recommendation === mode.mode ? "border-brand-400" : ""}`}>
                  <div className="mb-4 flex items-center justify-between"><h2 className="font-semibold">{mode.mode} transportation</h2>{r.recommendation === mode.mode && <span className="badge bg-green-100 text-green-700">Recommended</span>}</div>
                  <div className="grid grid-cols-2 gap-4 text-sm"><div><div className="text-ink-400">Distance</div><b>{mode.distance_km} km</b></div><div><div className="text-ink-400">Estimated cost</div><b>₹{mode.cost.toLocaleString()}</b></div><div><div className="text-ink-400">Cost per MT</div><b>₹{mode.cost_per_mt}</b></div><div><div className="text-ink-400">Transit</div><b>{mode.transit_hours} hours</b></div><div><div className="text-ink-400">Emissions</div><b>{mode.emissions_kg.toLocaleString()} kg CO2</b></div><div><div className="text-ink-400">Capacity</div><b>{mode.capacity_feasible ? "Feasible" : "Not feasible"}</b></div></div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export function InventoryPage() {
  const qc = useQueryClient();
  const push = useToast((s) => s.push);
  const [open, setOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState({ site_type: "WAREHOUSE", site_id: 1, cement_grade: "OPC 43", available_stock_mt: 1000, reserved_stock_mt: 100, dispatched_stock_mt: 200, incoming_stock_mt: 300, storage_capacity_mt: 5000 });
  const inventory = useQuery({ queryKey: ["cement-inventory"], queryFn: cementApi.inventory });
  const save = useMutation({
    mutationFn: () => editingId === null
      ? cementApi.createInventory(form)
      : cementApi.updateInventory(editingId, form),
    onSuccess: () => {
      push(editingId === null ? "Inventory record created" : "Inventory record updated", "success");
      setOpen(false);
      setEditingId(null);
      qc.invalidateQueries({ queryKey: ["cement-inventory"] });
    },
    onError: (e: any) => push(e.message, "error"),
  });
  const remove = useMutation({
    mutationFn: (id: number) => cementApi.deleteInventory(id),
    onSuccess: () => { push("Inventory record deleted", "success"); qc.invalidateQueries({ queryKey: ["cement-inventory"] }); },
    onError: (e: any) => push(e.message, "error"),
  });
  const openNewInventory = () => {
    setEditingId(null);
    setForm({ site_type: "WAREHOUSE", site_id: 1, cement_grade: "OPC 43", available_stock_mt: 1000, reserved_stock_mt: 100, dispatched_stock_mt: 200, incoming_stock_mt: 300, storage_capacity_mt: 5000 });
    setOpen(true);
  };
  const openEditInventory = (row: any) => {
    setEditingId(row.id);
    setForm({
      site_type: row.site_type,
      site_id: row.site_id,
      cement_grade: row.cement_grade,
      available_stock_mt: row.available_stock_mt,
      reserved_stock_mt: row.reserved_stock_mt,
      dispatched_stock_mt: row.dispatched_stock_mt,
      incoming_stock_mt: row.incoming_stock_mt,
      storage_capacity_mt: row.storage_capacity_mt,
    });
    setOpen(true);
  };
  return (
    <div>
      <PageHeader title="Inventory Management" subtitle="Plant and warehouse stock position" actions={<button className="btn-primary" onClick={openNewInventory}>+ Inventory Record</button>} />
      <div className="p-6"><div className="card overflow-x-auto"><table className="w-full text-left text-sm"><thead className="border-b bg-ink-50 text-xs uppercase text-ink-500"><tr><th className="px-4 py-3">Location</th><th>Grade</th><th>Available</th><th>Reserved</th><th>Incoming</th><th>Dispatched</th><th></th></tr></thead><tbody>{(inventory.data || []).map((i: any) => <tr key={i.id} className="border-b"><td className="px-4 py-3">{i.site_type} #{i.site_id}</td><td>{i.cement_grade}</td><td>{i.available_stock_mt} MT</td><td>{i.reserved_stock_mt} MT</td><td>{i.incoming_stock_mt} MT</td><td>{i.dispatched_stock_mt} MT</td><td className="pr-4"><div className="flex items-center gap-3"><button className="text-xs text-brand-700" onClick={() => openEditInventory(i)}>Edit</button><button className="text-xs text-red-600" onClick={() => { if (window.confirm("Delete this inventory record?")) remove.mutate(i.id); }}>Delete</button></div></td></tr>)}</tbody></table></div></div>
      <Modal open={open} onClose={() => { setOpen(false); setEditingId(null); }} title={editingId === null ? "New inventory record" : "Edit inventory record"}>
        <div className="grid grid-cols-2 gap-3">
          <div><label className="label">Location type</label><select className="input" value={form.site_type} onChange={(e) => setForm({ ...form, site_type: e.target.value })}><option>WAREHOUSE</option><option>PLANT</option></select></div>
          <div><label className="label">Location ID</label><input className="input" type="number" min={1} value={form.site_id} onChange={(e) => setForm({ ...form, site_id: Number(e.target.value) })} /></div>
          <div><label className="label">Cement grade</label><select className="input" value={form.cement_grade} onChange={(e) => setForm({ ...form, cement_grade: e.target.value })}>{["OPC 43","OPC 53","PPC","PSC"].map((g) => <option key={g}>{g}</option>)}</select></div>
          <div><label className="label">Available stock (MT)</label><input className="input" type="number" min={0} value={form.available_stock_mt} onChange={(e) => setForm({ ...form, available_stock_mt: Number(e.target.value) })} /></div>
          <div><label className="label">Reserved stock (MT)</label><input className="input" type="number" min={0} value={form.reserved_stock_mt} onChange={(e) => setForm({ ...form, reserved_stock_mt: Number(e.target.value) })} /></div>
          <div><label className="label">Dispatched stock (MT)</label><input className="input" type="number" min={0} value={form.dispatched_stock_mt} onChange={(e) => setForm({ ...form, dispatched_stock_mt: Number(e.target.value) })} /></div>
          <div><label className="label">Incoming stock (MT)</label><input className="input" type="number" min={0} value={form.incoming_stock_mt} onChange={(e) => setForm({ ...form, incoming_stock_mt: Number(e.target.value) })} /></div>
          <div><label className="label">Storage capacity (MT)</label><input className="input" type="number" min={0} value={form.storage_capacity_mt} onChange={(e) => setForm({ ...form, storage_capacity_mt: Number(e.target.value) })} /></div>
        </div>
        <div className="mt-4 flex justify-end gap-2"><button className="btn-ghost" onClick={() => { setOpen(false); setEditingId(null); }}>Cancel</button><button className="btn-primary" disabled={save.isPending} onClick={() => save.mutate()}>{editingId === null ? "Create" : "Save changes"}</button></div>
      </Modal>
    </div>
  );
}

export function EmissionsPage() {
  const emissions = useQuery({ queryKey: ["cement-emissions"], queryFn: cementApi.emissions });
  const e = emissions.data;
  return (
    <div><PageHeader title="Emissions Intelligence" subtitle="Estimated logistics emissions by transport mode" /><div className="grid grid-cols-1 gap-4 p-6 md:grid-cols-2">
      {e && ["road","rail"].map((mode) => <div key={mode} className="card p-5"><div className="text-sm text-ink-500">{mode.toUpperCase()} emissions factor</div><div className="mt-2 text-3xl font-semibold">{e[mode].kg_co2_per_tonne_km} kg</div><div className="mt-1 text-xs text-ink-400">CO2 per tonne-kilometre</div></div>)}
      {e && <div className="card p-5 md:col-span-2"><div className="text-sm font-medium">Assumptions</div><p className="mt-2 text-sm text-ink-500">{e.assumption}</p></div>}
    </div></div>
  );
}
