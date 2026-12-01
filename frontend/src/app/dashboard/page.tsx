
"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api, { getApiErrorMessage } from "@/lib/api";
import { logoutEmployee } from "@/lib/auth";

// ============================================================
// TYPES
// ============================================================

interface Customer {
  id: number;
  full_name: string;
  email: string;
  phone: string;
  company: string;
}

interface Ticket {
  id: number;
  ticket_number: string;
  customer: number;
  created_by_username: string;
  assigned_to_username: string | null;
  subject: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  ai_category: string | null;
  ai_priority: string | null;
  ai_department: string | null;
  ai_summary: string | null;
  ai_confidence: number | null;
  resolution_notes: string;
  created_at: string;
  resolved_at: string | null;
}

const emptyCustomer = {
  full_name: "",
  email: "",
  phone: "",
  company: "",
};

const emptyTicket = {
  customer: "",
  subject: "",
  description: "",
};

// ============================================================
// DASHBOARD
// ============================================================

export default function DashboardPage() {
  const router = useRouter();

  const [customers, setCustomers] = useState<Customer[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);

  const [customerForm, setCustomerForm] = useState(emptyCustomer);
  const [ticketForm, setTicketForm] = useState(emptyTicket);

  const [loading, setLoading] = useState(true);
  const [savingCustomer, setSavingCustomer] = useState(false);
  const [savingTicket, setSavingTicket] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // ==========================================================
  // LOAD REAL DATABASE RECORDS
  // ==========================================================

  const loadDashboard = useCallback(async () => {
    try {
      setError("");

      const [customerResponse, ticketResponse] = await Promise.all([
        api.get<Customer[]>("/tickets/customers/"),
        api.get<Ticket[]>("/tickets/"),
      ]);

      setCustomers(customerResponse.data);
      setTickets(ticketResponse.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!localStorage.getItem("access_token")) {
      router.replace("/");
      return;
    }

    loadDashboard();
  }, [loadDashboard, router]);

  // ==========================================================
  // CREATE CUSTOMER
  // ==========================================================

  async function handleCreateCustomer(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setSavingCustomer(true);
    setError("");
    setSuccess("");

    try {
      await api.post("/tickets/customers/", customerForm);

      setCustomerForm(emptyCustomer);
      setSuccess("Customer created successfully.");

      await loadDashboard();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSavingCustomer(false);
    }
  }

  // ==========================================================
  // CREATE TICKET + AI ANALYSIS
  // ==========================================================

  async function handleCreateTicket(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setSavingTicket(true);
    setError("");
    setSuccess("");

    try {
      await api.post("/tickets/", {
        customer: Number(ticketForm.customer),
        subject: ticketForm.subject,
        description: ticketForm.description,
      });

      setTicketForm(emptyTicket);

      setSuccess(
        "Ticket created successfully. AI analysis was requested."
      );

      await loadDashboard();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSavingTicket(false);
    }
  }

  // ==========================================================
  // LOGOUT
  // ==========================================================

  function handleLogout() {
    logoutEmployee();
    router.replace("/");
  }

  // ==========================================================
  // STATISTICS
  // ==========================================================

  const openTickets = tickets.filter(
    (ticket) => ticket.status === "OPEN"
  ).length;

  const assignedTickets = tickets.filter(
    (ticket) => ticket.status === "ASSIGNED"
  ).length;

  const resolvedTickets = tickets.filter(
    (ticket) => ticket.status === "RESOLVED"
  ).length;

  const analyzedTickets = tickets.filter(
    (ticket) => Boolean(ticket.ai_summary)
  ).length;

  // ==========================================================
  // LOADING
  // ==========================================================

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-950 text-white">
        <p className="text-lg">Loading QueryDesk AI...</p>
      </main>
    );
  }

  // ==========================================================
  // UI
  // ==========================================================

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-8 text-slate-100 md:px-8">

      <div className="mx-auto max-w-7xl">

        {/* HEADER */}

        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">

          <div>
            <h1 className="text-3xl font-bold">
              QueryDesk <span className="text-cyan-400">AI</span>
            </h1>

            <p className="mt-2 text-sm text-slate-400">
              Customer Support Management Platform
            </p>
          </div>

          <div className="flex gap-3">

            <button
              onClick={loadDashboard}
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800"
            >
              Refresh
            </button>

            <button
              onClick={handleLogout}
              className="rounded-lg border border-red-500/40 px-4 py-2 text-sm text-red-300 hover:bg-red-500/10"
            >
              Logout
            </button>

          </div>

        </header>

        {/* ALERTS */}

        {error && (
          <div className="mb-5 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        {success && (
          <div className="mb-5 rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-300">
            {success}
          </div>
        )}

        {/* STATISTICS */}

        <section className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">

          {[
            { label: "Total Tickets", value: tickets.length },
            { label: "Open", value: openTickets },
            { label: "Assigned", value: assignedTickets },
            { label: "Resolved", value: resolvedTickets },
            { label: "AI Analysed", value: analyzedTickets },
          ].map((stat) => (
            <div
              key={stat.label}
              className="rounded-xl border border-slate-800 bg-slate-900 p-5"
            >
              <p className="text-sm text-slate-400">
                {stat.label}
              </p>

              <p className="mt-3 text-3xl font-bold">
                {stat.value}
              </p>
            </div>
          ))}

        </section>

        {/* FORMS */}

        <section className="mb-8 grid gap-6 lg:grid-cols-2">

          {/* CUSTOMER FORM */}

          <form
            onSubmit={handleCreateCustomer}
            className="rounded-xl border border-slate-800 bg-slate-900 p-6"
          >

            <h2 className="mb-5 text-xl font-semibold">
              Create Customer
            </h2>

            <div className="space-y-4">

              <input
                required
                placeholder="Customer full name"
                value={customerForm.full_name}
                onChange={(e) =>
                  setCustomerForm({
                    ...customerForm,
                    full_name: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <input
                type="email"
                placeholder="Email address"
                value={customerForm.email}
                onChange={(e) =>
                  setCustomerForm({
                    ...customerForm,
                    email: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <input
                required
                placeholder="Phone number"
                value={customerForm.phone}
                onChange={(e) =>
                  setCustomerForm({
                    ...customerForm,
                    phone: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <input
                placeholder="Company (optional)"
                value={customerForm.company}
                onChange={(e) =>
                  setCustomerForm({
                    ...customerForm,
                    company: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <button
                type="submit"
                disabled={savingCustomer}
                className="w-full rounded-lg bg-cyan-600 px-4 py-3 font-semibold hover:bg-cyan-500 disabled:opacity-50"
              >
                {savingCustomer ? "Saving..." : "Create Customer"}
              </button>

            </div>
          </form>

          {/* TICKET FORM */}

          <form
            onSubmit={handleCreateTicket}
            className="rounded-xl border border-slate-800 bg-slate-900 p-6"
          >

            <h2 className="mb-5 text-xl font-semibold">
              Create Support Ticket
            </h2>

            <div className="space-y-4">

              <select
                required
                value={ticketForm.customer}
                onChange={(e) =>
                  setTicketForm({
                    ...ticketForm,
                    customer: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              >
                <option value="">Select customer</option>

                {customers.map((customer) => (
                  <option key={customer.id} value={customer.id}>
                    {customer.full_name} — {customer.phone}
                  </option>
                ))}
              </select>

              <input
                required
                minLength={3}
                placeholder="Ticket subject"
                value={ticketForm.subject}
                onChange={(e) =>
                  setTicketForm({
                    ...ticketForm,
                    subject: e.target.value,
                  })
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <textarea
                required
                minLength={10}
                rows={5}
                placeholder="Describe the customer's issue..."
                value={ticketForm.description}
                onChange={(e) =>
                  setTicketForm({
                    ...ticketForm,
                    description: e.target.value,
                  })
                }
                className="w-full resize-y rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-cyan-500"
              />

              <button
                type="submit"
                disabled={savingTicket || customers.length === 0}
                className="w-full rounded-lg bg-cyan-600 px-4 py-3 font-semibold hover:bg-cyan-500 disabled:opacity-50"
              >
                {savingTicket
                  ? "Creating Ticket..."
                  : "Create Ticket + AI Analysis"}
              </button>

              {customers.length === 0 && (
                <p className="text-xs text-amber-300">
                  Create a customer before creating a ticket.
                </p>
              )}

            </div>
          </form>

        </section>

        {/* TICKET LIST */}

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">

          <div className="mb-6">
            <h2 className="text-xl font-semibold">
              Support Tickets
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              Records retrieved from Django and PostgreSQL
            </p>
          </div>

          {tickets.length === 0 ? (

            <p className="py-10 text-center text-slate-400">
              No tickets found.
            </p>

          ) : (

            <div className="space-y-5">

              {tickets.map((ticket) => (

                <article
                  key={ticket.id}
                  className="rounded-xl border border-slate-800 bg-slate-950 p-5"
                >

                  {/* TICKET HEADER */}

                  <div className="flex flex-wrap items-start justify-between gap-4">

                    <div>
                      <p className="text-xs font-semibold text-cyan-400">
                        {ticket.ticket_number}
                      </p>

                      <h3 className="mt-2 text-lg font-semibold">
                        {ticket.subject}
                      </h3>

                      <p className="mt-1 text-sm text-slate-400">
                        Created by: {ticket.created_by_username}
                      </p>
                    </div>

                    <div className="flex flex-wrap gap-2 text-xs">

                      <span className="rounded-full bg-slate-800 px-3 py-1">
                        {ticket.status}
                      </span>

                      <span className="rounded-full bg-amber-500/10 px-3 py-1 text-amber-300">
                        {ticket.priority}
                      </span>

                    </div>

                  </div>

                  {/* DESCRIPTION */}

                  <p className="mt-4 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                    {ticket.description}
                  </p>

                  {/* AI ANALYSIS */}

                  {ticket.ai_summary && (

                    <div className="mt-5 rounded-lg border border-cyan-500/20 bg-cyan-500/5 p-4">

                      <h4 className="font-semibold text-cyan-300">
                        AI Ticket Analysis
                      </h4>

                      <div className="mt-4 grid gap-3 text-sm sm:grid-cols-2">

                        <p>
                          <span className="text-slate-400">
                            Category:{" "}
                          </span>
                          {ticket.ai_category}
                        </p>

                        <p>
                          <span className="text-slate-400">
                            AI Priority:{" "}
                          </span>
                          {ticket.ai_priority}
                        </p>

                        <p>
                          <span className="text-slate-400">
                            Department:{" "}
                          </span>
                          {ticket.ai_department}
                        </p>

                        <p>
                          <span className="text-slate-400">
                            Confidence:{" "}
                          </span>

                          {ticket.ai_confidence !== null
                            ? `${(ticket.ai_confidence * 100).toFixed(0)}%`
                            : "Unavailable"}
                        </p>

                      </div>

                      <div className="mt-4">
                        <p className="mb-2 text-sm font-medium text-slate-300">
                          AI Summary
                        </p>

                        <p className="text-sm leading-6 text-slate-400">
                          {ticket.ai_summary}
                        </p>
                      </div>

                    </div>

                  )}

                  {!ticket.ai_summary && (
                    <p className="mt-4 text-xs text-slate-500">
                      AI analysis not available for this ticket.
                    </p>
                  )}

                  {/* ASSIGNMENT */}

                  {ticket.assigned_to_username && (
                    <p className="mt-4 text-sm text-slate-400">
                      Assigned to: {ticket.assigned_to_username}
                    </p>
                  )}

                  {/* RESOLUTION */}

                  {ticket.resolution_notes && (

                    <div className="mt-4 rounded-lg border border-emerald-500/20 bg-emerald-500/5 p-4">

                      <p className="text-sm font-semibold text-emerald-300">
                        Resolution Notes
                      </p>

                      <p className="mt-2 text-sm leading-6 text-slate-300">
                        {ticket.resolution_notes}
                      </p>

                    </div>

                  )}

                </article>

              ))}

            </div>

          )}

        </section>

        {/* FOOTER */}

        <footer className="mt-8 text-center text-xs text-slate-500">
          QueryDesk AI · Intelligent Support Operations
        </footer>

      </div>

    </main>
  );
}
