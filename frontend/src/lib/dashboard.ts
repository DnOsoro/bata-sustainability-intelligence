import { fetchApi } from "./api";

import type {
  DashboardSummary,
  MonthlyEmissionsResponse,
  SiteEmissionsResponse,
  CAPSummary,
  CAPRootCausesResponse,
  CAPSeverityResponse,
  MonthlySafetyResponse,
  SiteSafetyResponse,
  SupplierSummary,
  SupplierRiskResponse,
  HighRiskSuppliersResponse,
  DataQualityResponse,
} from "./types";

export interface DashboardData {
  summary: DashboardSummary;
  monthlyEmissions: MonthlyEmissionsResponse;
  siteEmissions: SiteEmissionsResponse;
  capSummary: CAPSummary;
  capRootCauses: CAPRootCausesResponse;
  capSeverity: CAPSeverityResponse;
  monthlySafety: MonthlySafetyResponse;
  siteSafety: SiteSafetyResponse;
  supplierSummary: SupplierSummary;
  supplierRisk: SupplierRiskResponse;
  highRiskSuppliers: HighRiskSuppliersResponse;
  dataQuality: DataQualityResponse;
}

async function fetchOptionalApi<T extends { data: unknown[] }>(
  endpoint: string,
): Promise<T> {
  try {
    return await fetchApi<T>(endpoint);
  } catch (err) {
    if (err instanceof Error && err.message.includes("404")) {
      return { data: [] } as unknown as T;
    }
    throw err;
  }
}

export async function fetchDashboardData(
  year: number | "all" = 2026,
  country: string = "All countries",
): Promise<DashboardData> {
  const monthlySafetyYear = year === "all" ? 2026 : year;

  const filters = new URLSearchParams();
  filters.set("year", String(year));

  if (country !== "All countries") {
    filters.set("country", country);
  }

  const filteredQuery = filters.toString();

  const countryQuery = new URLSearchParams();
  if (country !== "All countries") {
    countryQuery.set("country", country);
  }

  const countryParams = countryQuery.toString();
  const countrySuffix = countryParams ? `?${countryParams}` : "";

  const [
    summary,
    monthlyEmissions,
    siteEmissions,
    capSummary,
    capRootCauses,
    capSeverity,
    monthlySafety,
    siteSafety,
    supplierSummary,
    supplierRisk,
    highRiskSuppliers,
    dataQuality,
  ] = await Promise.all([
    fetchApi<DashboardSummary>("/api/v1/dashboard"),

    fetchOptionalApi<MonthlyEmissionsResponse>(
      `/api/v1/analytics/emissions/monthly${countrySuffix}`,
    ),

    fetchOptionalApi<SiteEmissionsResponse>(
      `/api/v1/analytics/emissions/sites?${filteredQuery}`,
    ),

    fetchApi<CAPSummary>(
      `/api/v1/analytics/caps/summary?${filteredQuery}`,
    ),

    fetchApi<CAPRootCausesResponse>(
      `/api/v1/analytics/caps/root-causes?${filteredQuery}`,
    ),

    fetchApi<CAPSeverityResponse>(
      `/api/v1/analytics/caps/severity?${filteredQuery}`,
    ),

    fetchOptionalApi<MonthlySafetyResponse>(
      `/api/v1/analytics/safety/monthly?year=${monthlySafetyYear}${countrySuffix ? `&${countryParams}` : ""}`,
    ),

    fetchOptionalApi<SiteSafetyResponse>(
      `/api/v1/analytics/safety/sites?${filteredQuery}`,
    ),

    fetchApi<SupplierSummary>(
      `/api/v1/analytics/suppliers/summary?${filteredQuery}`,
    ),

    fetchApi<SupplierRiskResponse>(
      `/api/v1/analytics/suppliers/risk-distribution?${filteredQuery}`,
    ),

    fetchApi<HighRiskSuppliersResponse>(
      `/api/v1/analytics/suppliers/high-risk?${filteredQuery}`,
    ),

    fetchApi<DataQualityResponse>(
      "/api/v1/analytics/data-quality",
    ),
  ]);

  return {
    summary,
    monthlyEmissions,
    siteEmissions,
    capSummary,
    capRootCauses,
    capSeverity,
    monthlySafety,
    siteSafety,
    supplierSummary,
    supplierRisk,
    highRiskSuppliers,
    dataQuality,
  };
}
