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

export async function fetchDashboardData(
  year: number | "all" = 2026,
): Promise<DashboardData> {
  const monthlySafetyYear = year === "all" ? 2026 : year;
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
    fetchApi<MonthlyEmissionsResponse>("/api/v1/analytics/emissions/monthly"),
    fetchApi<SiteEmissionsResponse>(
      `/api/v1/analytics/emissions/sites?year=${year}`,
    ),
    fetchApi<CAPSummary>("/api/v1/analytics/caps/summary"),
    fetchApi<CAPRootCausesResponse>("/api/v1/analytics/caps/root-causes"),
    fetchApi<CAPSeverityResponse>("/api/v1/analytics/caps/severity"),
    fetchApi<MonthlySafetyResponse>(
      `/api/v1/analytics/safety/monthly?year=${monthlySafetyYear}`,
    ),
    fetchApi<SiteSafetyResponse>(
      `/api/v1/analytics/safety/sites?year=${year}`,
    ),
    fetchApi<SupplierSummary>("/api/v1/analytics/suppliers/summary"),
    fetchApi<SupplierRiskResponse>(
      "/api/v1/analytics/suppliers/risk-distribution",
    ),
    fetchApi<HighRiskSuppliersResponse>(
      "/api/v1/analytics/suppliers/high-risk",
    ),
    fetchApi<DataQualityResponse>("/api/v1/analytics/data-quality"),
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
