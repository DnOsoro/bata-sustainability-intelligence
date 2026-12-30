"use client";

import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowDownRight,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  ChevronDown,
  ClipboardCheck,
  Factory,
  FileCheck2,
  Leaf,
  LayoutDashboard,
  LoaderCircle,
  ShieldAlert,
  Users,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import BataMotionBackground from "@/components/bata-motion-background";
import AIAssistant from "@/components/ai-assistant";
import { fetchDashboardData } from "@/lib/dashboard";
import type { DashboardData } from "@/lib/dashboard";

const RED = "#C8102E";
const COLORS = ["#C8102E", "#E6A0AA", "#333333", "#D9A441", "#8296A8", "#A8B5A2"];

const money = (value: number) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);

const number = (value: number) =>
  new Intl.NumberFormat("en-US").format(value);

function MetricCard({
  label,
  value,
  detail,
  icon: Icon,
  tone = "red",
}: {
  label: string;
  value: string;
  detail: string;
  icon: typeof Leaf;
  tone?: "red" | "green" | "amber" | "dark";
}) {
  return (
    <article className="metric-card">
      <div className={`metric-icon ${tone}`}>
        <Icon size={19} />
      </div>
      <p className="metric-label">{label}</p>
      <p className="metric-value">{value}</p>
      <p className="metric-detail">{detail}</p>
    </article>
  );
}

function Panel({
  title,
  subtitle,
  children,
  className = "",
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section className={`panel ${className}`}>
      <div className="panel-heading">
        <div>
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
      </div>
      {children}
    </section>
  );
}

export default function Home() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [activePage, setActivePage] = useState<
    "dashboard" | "ai" | "insights"
  >("dashboard");
  const [year, setYear] = useState<number | "all">(2026);
  const [country, setCountry] = useState("All countries");
  const [allCountries, setAllCountries] = useState<string[]>(["All countries"]);
  const [loadedFilters, setLoadedFilters] = useState<{
    year: number | "all";
    country: string;
  } | null>(null);
  const [retryCount, setRetryCount] = useState(0);
  const [error, setError] = useState<{
    year: number | "all";
    country: string;
    message: string;
  } | null>(null);

  const currentError =
    error?.year === year && error?.country === country
      ? error.message
      : "";

  const loading =
    (!loadedFilters ||
      loadedFilters.year !== year ||
      loadedFilters.country !== country) &&
    !currentError;

  useEffect(() => {
    let active = true;

    fetchDashboardData(year, country)
      .then((result) => {
        if (active) {
          setData(result);
          if (country === "All countries") {
            const discovered = Array.from(
              new Set([
                ...result.siteEmissions.data.map((site) => site.Country),
                ...result.siteSafety.data.map((site) => site.Country),
                ...result.highRiskSuppliers.data.map((supplier) => supplier.Country),
              ]),
            )
              .filter(Boolean)
              .sort();
            if (discovered.length > 0) {
              setAllCountries(["All countries", ...discovered]);
            }
          }
          setLoadedFilters({ year, country });
          setError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setError({
            year,
            country,
            message: err instanceof Error
              ? err.message
              : "Unable to load dashboard data.",
          });
        }
      });

    return () => {
      active = false;
    };
  }, [year, country, retryCount]);

  const countries = allCountries;

  const visibleEmissions =
    data?.siteEmissions.data.filter(
      (site) => country === "All countries" || site.Country === country,
    ) ?? [];

  const visibleSafety =
    data?.siteSafety.data.filter(
      (site) => country === "All countries" || site.Country === country,
    ) ?? [];

  const visibleSuppliers =
    data?.highRiskSuppliers.data.filter(
      (supplier) =>
        country === "All countries" || supplier.Country === country,
    ) ?? [];

  const emissionsChange =
    data?.summary.Environmental_and_Safety_KPIs.Intensity_Change_Pct ?? 0;

  if (loading && !data) {
    return (
      <main className="loading-screen">
        <LoaderCircle className="loading-spinner" size={34} />
        <h1>Bata Sustainability Intelligence</h1>
        <p>Loading validated sustainability data...</p>
      </main>
    );
  }

  if (currentError && !data) {
    return (
      <main className="loading-screen">
        <AlertTriangle size={36} color={RED} />
        <h1>Dashboard data unavailable</h1>
        <p>{currentError}</p>
        <button className="retry-button" onClick={() => setRetryCount((count) => count + 1)}>
          Retry connection
        </button>
      </main>
    );
  }

  if (!data) return null;

  const emissionsByYear = data.monthlyEmissions.data.reduce<
    Record<string, number>
  >((totals, item) => {
    const key = String(item.Year);
    totals[key] = (totals[key] ?? 0) + item.Total_Emissions_tCO2e;
    return totals;
  }, {});

  const emissionsComparison = [2025, 2026]
    .filter((itemYear) => year === "all" || itemYear === year)
    .map((itemYear) => ({
      year: String(itemYear),
      emissions: emissionsByYear[String(itemYear)] ?? 0,
    }));

  const monthlyMap = new Map<string, { month: string; "2025"?: number; "2026"?: number }>();
  data.monthlyEmissions.data.forEach((item) => {
    const existing = monthlyMap.get(item.Month_Name) ?? { month: item.Month_Name };
    existing[String(item.Year) as "2025" | "2026"] =
      item.Total_Emissions_tCO2e;
    monthlyMap.set(item.Month_Name, existing);
  });
  const monthlyData = Array.from(monthlyMap.values()).map((item) => ({
    ...item,
    "2025": year === "all" || year === 2025 ? item["2025"] : undefined,
    "2026": year === "all" || year === 2026 ? item["2026"] : undefined,
  }));

  const rootCauseData = data.capRootCauses.data;
  const riskData = data.supplierRisk.data;

  const environmentalTotals = visibleEmissions.reduce(
    (totals, site) => ({
      electricity: totals.electricity + site.Electricity_MWh,
      diesel: totals.diesel + site.Diesel_Litres,
      emissionsKg: totals.emissionsKg + site.Total_Emissions_kgCO2e,
      emissionsTonnes: totals.emissionsTonnes + site.Total_Emissions_tCO2e,
      pairs: totals.pairs + site.Pairs_Produced,
    }),
    { electricity: 0, diesel: 0, emissionsKg: 0, emissionsTonnes: 0, pairs: 0 },
  );

  const safetyTotals = visibleSafety.reduce(
    (totals, site) => ({
      lti: totals.lti + site.LTI,
      hours: totals.hours + site.Hours_Worked,
      nearMisses: totals.nearMisses + site.Near_Misses,
    }),
    { lti: 0, hours: 0, nearMisses: 0 },
  );

  const filteredIntensity =
    environmentalTotals.pairs > 0
      ? environmentalTotals.emissionsKg / environmentalTotals.pairs
      : 0;

  const filteredLTIFR =
    safetyTotals.hours > 0
      ? (safetyTotals.lti * 1_000_000) / safetyTotals.hours
      : 0;

  const hasEnvData = visibleEmissions.length > 0;
  const hasSafetyData = visibleSafety.length > 0;

  return (
    <div className="app-shell">
      <BataMotionBackground />
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">B</div>
          <div>
            <strong>BATA</strong>
            <span>SUSTAINABILITY</span>
          </div>
        </div>

        <div className="sidebar-section-label">WORKSPACE</div>
        <nav className="side-nav">
          <button
            type="button"
            className={`nav-link ${activePage === "dashboard" ? "active" : ""}`}
            onClick={() => setActivePage("dashboard")}
          >
            <LayoutDashboard size={18} />
            <span>Dashboard</span>
          </button>
          <button
            type="button"
            className={`nav-link ${activePage === "ai" ? "active" : ""}`}
            onClick={() => setActivePage("ai")}
          >
            <Bot size={18} />
            <span>AI Assistant</span>
          </button>
          <button
            type="button"
            className={`nav-link ${activePage === "insights" ? "active" : ""}`}
            onClick={() => setActivePage("insights")}
          >
            <Activity size={18} />
            <span>Insights</span>
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-status">
            <span className="status-dot" />
            <span>Data pipeline connected</span>
          </div>
          <div className="sidebar-footer">
            Sustainability Intelligence
            <span>Assessment reporting platform</span>
          </div>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <header className="topbar">
          <div>
            <p className="eyebrow">GLOBAL SUSTAINABILITY</p>
            <h1>
              {activePage === "dashboard"
                ? "Sustainability Overview"
                : activePage === "ai"
                  ? "AI Sustainability Assistant"
                  : "Management Insights"}
            </h1>
          </div>
          {activePage === "dashboard" && (
          <div className="header-controls">
            <label>
              <span>COUNTRY</span>
              <div className="select-wrap">
                <Factory size={15} />
                <select
                  value={country}
                  onChange={(event) => setCountry(event.target.value)}
                >
                  {countries.map((item) => (
                    <option key={item}>{item}</option>
                  ))}
                </select>
                <ChevronDown size={14} />
              </div>
            </label>
            <label>
              <span>REPORTING YEAR</span>
              <div className="select-wrap">
                <select
                  value={year}
                  onChange={(event) =>
                    setYear(event.target.value === "all" ? "all" : Number(event.target.value))
                  }
                >
                  <option value="all">All</option>
                  <option value={2026}>2026</option>
                  <option value={2025}>2025</option>
                </select>
                <ChevronDown size={14} />
              </div>
            </label>
          </div>
          )}
        </header>

        <div className="content-area">
          {activePage === "dashboard" && (
          <>
          <div className="reporting-note">
            <span className="status-dot" />
            Reporting period: January–November {year === "all" ? "2025–2026" : year}
            <span className="note-divider">|</span>
            Reporting date: 30 November 2026
            {loading && <span className="refreshing">Updating data...</span>}
          </div>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>Performance at a glance</h2>
                <p>Key sustainability indicators across the reporting period</p>
              </div>
              <span className="section-tag">FILTERED VIEW</span>
            </div>

            <div className="metrics-grid">
              <MetricCard
                label="TOTAL EMISSIONS"
                value={hasEnvData ? `${number(environmentalTotals.emissionsTonnes)} t` : "N/A"}
                detail={hasEnvData ? `${number(environmentalTotals.electricity)} MWh electricity` : `No site records for ${country}`}
                icon={Leaf}
                tone="green"
              />
              <MetricCard
                label="EMISSIONS INTENSITY"
                value={hasEnvData ? filteredIntensity.toFixed(3) : "N/A"}
                detail={hasEnvData ? "kgCO₂e per pair produced" : "No manufacturing site data"}
                icon={Activity}
                tone="red"
              />
              <MetricCard
                label="SUPPLIER COVERAGE"
                value={`${data.supplierSummary.coverage_pct.toFixed(2)}%`}
                detail={`${data.supplierSummary.audited_suppliers} of ${data.supplierSummary.total_suppliers} suppliers audited`}
                icon={Users}
                tone="dark"
              />
              <MetricCard
                label="HIGH-RISK SUPPLIERS"
                value={String(data.supplierSummary.high_risk_suppliers)}
                detail={money(data.supplierSummary.high_risk_annual_spend_usd) + " annual spend"}
                icon={ShieldAlert}
                tone="amber"
              />
              <MetricCard
                label="OPEN CAPs"
                value={number(data.capSummary.open_caps)}
                detail={`${data.capSummary.overdue_open_caps} overdue actions`}
                icon={ClipboardCheck}
                tone="red"
              />
              <MetricCard
                label="ON-TIME CAP CLOSURE"
                value={`${data.capSummary.on_time_closure_rate_pct.toFixed(2)}%`}
                detail={`${data.capSummary.closed_on_time} closed on time`}
                icon={CheckCircle2}
                tone="green"
              />
              <MetricCard
                label="LOST TIME INJURIES"
                value={hasSafetyData ? number(safetyTotals.lti) : "N/A"}
                detail={hasSafetyData ? `LTIFR ${filteredLTIFR.toFixed(3)}` : `No site records for ${country}`}
                icon={AlertTriangle}
                tone="amber"
              />
              <MetricCard
                label="LATEST AUDIT SCORE"
                value={`${data.supplierSummary.average_latest_audit_score.toFixed(2)}%`}
                detail={`${data.supplierSummary.suppliers_with_latest_zt} suppliers with latest ZT findings`}
                icon={FileCheck2}
                tone="dark"
              />
            </div>
          </section>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>Environmental performance</h2>
                <p>Carbon footprint and production efficiency</p>
              </div>
              <span className="section-tag">tCO₂e · JAN–NOV</span>
            </div>

            <div className="charts-grid two-columns">
              <Panel
                title="Monthly emissions comparison"
                subtitle="2025 vs 2026 · tonnes CO₂ equivalent"
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={monthlyData}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="month" tickLine={false} axisLine={false} />
                      <YAxis
                        tickLine={false}
                        axisLine={false}
                        width={48}
                        tickFormatter={(value: number) => `${value}`}
                      />
                      <Tooltip />
                      <Legend />
                      {(year === "all" || year === 2025) && (
                        <Line
                          type="monotone"
                          dataKey="2025"
                          stroke="#9CA3AF"
                          strokeWidth={2}
                          dot={false}
                        />
                      )}
                      {(year === "all" || year === 2026) && (
                        <Line
                          type="monotone"
                          dataKey="2026"
                          stroke={RED}
                          strokeWidth={2.8}
                          dot={{ r: 3 }}
                        />
                      )}
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </Panel>

              <Panel
                title="Annual emissions comparison"
                subtitle="Year-to-date emissions · January–November"
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={emissionsComparison} barSize={52}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="year" tickLine={false} axisLine={false} />
                      <YAxis tickLine={false} axisLine={false} />
                      <Tooltip />
                      <Bar dataKey="emissions" radius={[5, 5, 0, 0]}>
                        {emissionsComparison.map((item) => (
                          <Cell
                            key={item.year}
                            fill={item.year === "2026" ? RED : "#AEB5BE"}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                {year !== 2025 && country === "All countries" && (
                  <div className="comparison-note">
                    <span className={emissionsChange <= 0 ? "positive" : "negative"}>
                      {emissionsChange <= 0 ? (
                        <ArrowDownRight size={15} />
                      ) : (
                        <ArrowUpRight size={15} />
                      )}
                      {Math.abs(emissionsChange).toFixed(2)}%
                    </span>
                    <span>Change in emissions intensity vs 2025 · global</span>
                  </div>
                )}
              </Panel>

              <Panel
                title="Emissions by manufacturing site"
                subtitle={`${year} · ${country}`}
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={visibleEmissions} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                      <XAxis type="number" tickLine={false} axisLine={false} />
                      <YAxis
                        type="category"
                        dataKey="Site_ID"
                        tickLine={false}
                        axisLine={false}
                        width={42}
                      />
                      <Tooltip />
                      <Bar
                        dataKey="Total_Emissions_tCO2e"
                        name="Emissions (tCO₂e)"
                        fill={RED}
                        radius={[0, 5, 5, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>

              <Panel
                title="Emissions intensity by site"
                subtitle="kgCO₂e per pair produced"
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={visibleEmissions}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="Site_ID" tickLine={false} axisLine={false} />
                      <YAxis tickLine={false} axisLine={false} />
                      <Tooltip />
                      <Bar
                        dataKey="Emissions_Intensity_kgCO2e_per_Pair"
                        name="kgCO₂e / pair"
                        fill="#333333"
                        radius={[5, 5, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>
            </div>
          </section>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>Social and supplier performance</h2>
                <p>Workplace safety, corrective actions and supply-chain exposure</p>
              </div>
              <span className="section-tag">PEOPLE & SUPPLY CHAIN</span>
            </div>

            <div className="charts-grid two-columns">
              <Panel
                title="Workplace injuries by site"
                subtitle={`${year} · ${country}`}
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={visibleSafety}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="Site_ID" tickLine={false} axisLine={false} />
                      <YAxis tickLine={false} axisLine={false} />
                      <Tooltip />
                      <Bar dataKey="LTI" name="Lost time injuries" fill={RED} radius={[5, 5, 0, 0]} />
                      <Bar dataKey="Near_Misses" name="Near misses" fill="#D9A441" radius={[5, 5, 0, 0]} />
                      <Legend />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="mini-stat-row">
                  <span>Filtered LTIFR</span>
                  <strong>{hasSafetyData ? filteredLTIFR.toFixed(3) : "N/A"}</strong>
                  <span>{hasSafetyData ? `Near misses: ${number(safetyTotals.nearMisses)}` : "No site records"}</span>
                </div>
              </Panel>

              <Panel
                title="CAP root causes"
                subtitle={`${data.capSummary.total_caps} corrective action plans`}
              >
                <div className="chart-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart key={`rc-${year}-${country}`} data={rootCauseData} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                      <XAxis type="number" tickLine={false} axisLine={false} />
                      <YAxis
                        type="category"
                        dataKey="Root_Cause"
                        tickLine={false}
                        axisLine={false}
                        width={145}
                        tick={{ fontSize: 10 }}
                      />
                      <Tooltip />
                      <Bar dataKey="CAP_Count" name="CAPs" fill={RED} radius={[0, 5, 5, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>

              <Panel
                title="CAP status"
                subtitle="Status and overdue position measured as at 30 November 2026"
              >
                <div className="chart-area donut-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart key={`cap-${year}-${country}`}>
                      <Pie
                        data={[
                          { name: "Closed", value: data.capSummary.closed_caps },
                          { name: "Open · not overdue", value: data.capSummary.open_not_overdue_caps },
                          { name: "Overdue open", value: data.capSummary.overdue_open_caps },
                        ]}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={65}
                        outerRadius={100}
                        paddingAngle={3}
                      >
                        {COLORS.slice(0, 3).map((color, index) => (
                          <Cell key={index} fill={color} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="mini-stat-row">
                  <span>Overall closure rate</span>
                  <strong>{data.capSummary.overall_closure_rate_pct.toFixed(2)}%</strong>
                  <span>{data.capSummary.overdue_open_caps} overdue</span>
                </div>
              </Panel>

              <Panel
                title="Supplier risk distribution"
                subtitle={`${data.supplierSummary.total_suppliers} suppliers in the master register`}
              >
                <div className="chart-area donut-area">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart key={`risk-${year}-${country}`}>
                      <Pie
                        data={riskData}
                        dataKey="Supplier_Count"
                        nameKey="Risk_Status"
                        innerRadius={65}
                        outerRadius={100}
                        paddingAngle={3}
                      >
                        {riskData.map((item) => (
                          <Cell
                            key={item.Risk_Status}
                            fill={item.Risk_Status === "High Risk" ? RED : "#AEB5BE"}
                          />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </Panel>
            </div>
          </section>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>High-risk supplier register</h2>
                <p>Suppliers requiring priority sustainability oversight</p>
              </div>
              <span className="section-tag">{visibleSuppliers.length} SUPPLIERS SHOWN</span>
            </div>

            <Panel
              title="Priority supplier exposure"
              subtitle="High risk means latest audit score below 60 or latest audit has zero-tolerance findings"
            >
              <div className="table-scroll">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Supplier</th>
                      <th>Country</th>
                      <th>Tier</th>
                      <th>Category</th>
                      <th>Annual spend</th>
                      <th>Risk status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {visibleSuppliers.map((supplier) => (
                      <tr key={supplier.Supplier_ID}>
                        <td>
                          <strong>{supplier.Supplier_Name}</strong>
                          <span className="table-subtext">{supplier.Supplier_ID}</span>
                        </td>
                        <td>{supplier.Country}</td>
                        <td>{supplier.Tier}</td>
                        <td>{supplier.Category}</td>
                        <td>{money(supplier.Annual_Spend_USD)}</td>
                        <td><span className="risk-pill">High Risk</span></td>
                      </tr>
                    ))}
                    {visibleSuppliers.length === 0 && (
                      <tr>
                        <td colSpan={6} className="empty-cell">
                          No high-risk suppliers for this country.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </Panel>
          </section>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>Data quality and validation</h2>
                <p>Assessment-wide validation; these figures are not affected by dashboard filters</p>
              </div>
              <span className="section-tag">VALIDATION REPORT</span>
            </div>

            <div className="quality-grid">
              <div className="quality-card">
                <span>Original audit rows</span>
                <strong>{number(data.dataQuality.summary.Original_Audit_Rows)}</strong>
              </div>
              <div className="quality-card">
                <span>Deduplicated rows</span>
                <strong>{number(data.dataQuality.summary.After_Deduplication)}</strong>
              </div>
              <div className="quality-card">
                <span>Valid supplier audits</span>
                <strong>{number(data.dataQuality.summary.Supplier_Valid_Audit_Rows)}</strong>
              </div>
              <div className="quality-card warning">
                <span>Invalid scores</span>
                <strong>{number(data.dataQuality.summary.Invalid_Score_Rows)}</strong>
              </div>
              <div className="quality-card warning">
                <span>Unknown suppliers</span>
                <strong>{number(data.dataQuality.summary.Unknown_Supplier_Rows)}</strong>
              </div>
            </div>

            <Panel title="Recorded data-quality issues">
              <div className="table-scroll">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Issue</th>
                      <th>Rows affected</th>
                      <th>Data treatment</th>
                      <th>Source owner</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.dataQuality.issues.map((issue) => (
                      <tr key={issue.Issue_Type}>
                        <td><strong>{issue.Issue_Type}</strong></td>
                        <td>{issue.Rows_Affected}</td>
                        <td>{issue.Treatment}</td>
                        <td>{issue.Source_Owner}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Panel>
          </section>

          </>
          )}

          {activePage === "insights" && (
          <section className="section-block" id="insights">
            <div className="section-heading">
              <div>
                <h2>Management insights and recommendations</h2>
                <p>Priority areas indicated by the validated assessment results</p>
              </div>
              <span className="section-tag">MANAGEMENT ACTION</span>
            </div>

            <div className="insights-grid">
              <article className="insight-card">
                <span className="priority-label critical">PRIORITY 01 · SUPPLY CHAIN</span>
                <h3>Address high-risk supplier exposure</h3>
                <p>
                  {data.supplierSummary.high_risk_suppliers} suppliers are classified
                  as high risk, representing {money(data.supplierSummary.high_risk_annual_spend_usd)}
                  {" "}in annual spend. Prioritise corrective action verification
                  and follow-up audits.
                </p>
              </article>
              <article className="insight-card">
                <span className="priority-label high">PRIORITY 02 · CORRECTIVE ACTION</span>
                <h3>Reduce overdue corrective actions</h3>
                <p>
                  {data.capSummary.overdue_open_caps} of {data.capSummary.open_caps}
                  {" "}open CAPs are overdue. Assign accountable owners, review
                  root causes and escalate unresolved actions.
                </p>
              </article>
              <article className="insight-card">
                <span className="priority-label medium">PRIORITY 03 · ENVIRONMENT</span>
                <h3>Continue emissions-intensity improvement</h3>
                <p>
                  The selected view records emissions intensity of
                  {" "}{filteredIntensity.toFixed(3)} kgCO₂e per pair produced.
                  Monitor site-level differences and prioritise electricity
                  and diesel efficiency improvements.
                </p>
              </article>
              <article className="insight-card">
                <span className="priority-label medium">PRIORITY 04 · WORKPLACE SAFETY</span>
                <h3>Strengthen workplace safety performance</h3>
                <p>
                  The selected reporting period and country show {number(safetyTotals.lti)}
                  {" "}lost-time injuries and an LTIFR of {filteredLTIFR.toFixed(3)}.
                  Investigate recurring incidents, strengthen preventive controls
                  and improve workplace safety across operational sites.
                </p>
              </article>

              <article className="insight-card">
                <span className="priority-label high">PRIORITY 05 · AUDIT COMPLIANCE</span>
                <h3>Improve supplier audit coverage</h3>
                <p>
                  {data.supplierSummary.audited_suppliers} of {data.supplierSummary.total_suppliers}
                  {" "}suppliers have been audited, representing
                  {" "}{data.supplierSummary.coverage_pct.toFixed(2)}% coverage.
                  Follow up with the {data.supplierSummary.unaudited_suppliers}
                  {" "}suppliers without completed audits to improve supply-chain visibility.
                </p>
              </article>

              <article className="insight-card">
                <span className="priority-label critical">PRIORITY 06 · COUNTRY PERFORMANCE</span>
                <h3>Address country-level sustainability gaps</h3>
                <p>
                  {country === "All countries" ? "Across all countries" : `In ${country}`},
                  {" "}the current selection includes {visibleEmissions.length}
                  {" "}environmental site records and {visibleSafety.length}
                  {" "}safety site records. Compare site-level results, identify weaker
                  performance and develop targeted improvement plans.
                </p>
              </article>
            </div>
          </section>
          )}

          {activePage === "ai" && <AIAssistant />}

          <footer className="dashboard-footer">
            <span>BATA SUSTAINABILITY INTELLIGENCE</span>
            <span>Assessment reporting date: 30 November 2026 · Data period: January–November</span>
          </footer>
        </div>
      </main>
    </div>
  );
}
