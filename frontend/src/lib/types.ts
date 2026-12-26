export interface AnnualEnvironmentalSafety {
  Electricity_MWh: number;
  Diesel_Litres: number;
  Total_Emissions_kgCO2e: number;
  Total_Emissions_tCO2e: number;
  Pairs_Produced: number;
  Emissions_Intensity_kgCO2e_per_Pair: number;
  LTI: number;
  Hours_Worked: number;
  Near_Misses: number;
}

export interface DashboardSummary {
  Reporting_Date: string;

  Audit_Quality: {
    Original_Audit_Rows: number;
    Superseded_Rows_Removed: number;
    After_Deduplication: number;
    Unknown_Supplier_Rows: number;
    Supplier_Valid_Audit_Rows: number;
    Valid_Score_Rows: number;
    Invalid_Score_Rows: number;
  };

  Supplier_KPIs: {
    Supplier_Coverage_Count: number;
    Supplier_Coverage_Pct: number;
    Average_Latest_Audit_Score: number;
    Suppliers_With_Latest_ZT: number;
    High_Risk_Supplier_Count: number;
    High_Risk_Annual_Spend_USD: number;
  };

  CAP_KPIs: {
    Total_CAPs: number;
    Closed_CAPs: number;
    Open_CAPs: number;
    Overdue_Open_CAPs: number;
    Open_Not_Overdue_CAPs: number;
    Closed_On_Time: number;
    Closed_Late: number;
    On_Time_Closure_Rate_Pct: number;
  };

  Environmental_and_Safety_KPIs: {
    "2025": AnnualEnvironmentalSafety;
    "2026": AnnualEnvironmentalSafety;
    Intensity_Change_Pct: number;
    LTIFR_2026: number;
  };

  Emission_Factors: {
    Electricity_kgCO2e_per_kWh: Record<string, number>;
    Diesel_kgCO2e_per_Litre: number;
    Note: string;
  };
}

export interface MonthlyEmission {
  Year: number;
  Month_Number: number;
  Month_Name: string;
  Total_Emissions_tCO2e: number;
}

export interface MonthlyEmissionsResponse {
  unit: string;
  period: string;
  data: MonthlyEmission[];
}

export interface SiteEmission {
  Site_ID: string;
  Country: string;
  Electricity_MWh: number;
  Diesel_Litres: number;
  Pairs_Produced: number;
  Total_Emissions_kgCO2e: number;
  Total_Emissions_tCO2e: number;
  LTI: number;
  Hours_Worked: number;
  Emissions_Intensity_kgCO2e_per_Pair: number;
}

export interface SiteEmissionsResponse {
  year: number | "all";
  unit: string;
  data: SiteEmission[];
}

export interface CAPSummary {
  total_caps: number;
  closed_caps: number;
  open_caps: number;
  overdue_open_caps: number;
  open_not_overdue_caps: number;
  closed_on_time: number;
  closed_late: number;
  overall_closure_rate_pct: number;
  on_time_closure_rate_pct: number;
}

export interface CAPRootCause {
  Root_Cause: string;
  CAP_Count: number;
}

export interface CAPRootCausesResponse {
  total_caps: number;
  data: CAPRootCause[];
}

export interface CAPSeverity {
  Severity: string;
  CAP_Count: number;
}

export interface CAPSeverityResponse {
  total_caps: number;
  data: CAPSeverity[];
}

export interface MonthlySafety {
  Month_Number: number;
  Month_Name: string;
  LTI: number;
  Near_Misses: number;
  Hours_Worked: number;
  LTIFR: number;
}

export interface MonthlySafetyResponse {
  year: number;
  period: string;
  data: MonthlySafety[];
}

export interface SiteSafety {
  Site_ID: string;
  Country: string;
  LTI: number;
  Near_Misses: number;
  Hours_Worked: number;
  LTIFR: number;
}

export interface SiteSafetyResponse {
  year: number | "all";
  data: SiteSafety[];
}

export interface SupplierSummary {
  total_suppliers: number;
  audited_suppliers: number;
  unaudited_suppliers: number;
  coverage_pct: number;
  average_latest_audit_score: number;
  suppliers_with_latest_zt: number;
  high_risk_suppliers: number;
  high_risk_annual_spend_usd: number;
}

export interface SupplierRisk {
  Risk_Status: string;
  Supplier_Count: number;
}

export interface SupplierRiskResponse {
  total_suppliers: number;
  data: SupplierRisk[];
}

export interface HighRiskSupplier {
  Supplier_ID: string;
  Supplier_Name: string;
  Country: string;
  Tier: string;
  Category: string;
  Annual_Spend_USD: number;
  Risk_Status: string;
}

export interface HighRiskSuppliersResponse {
  total_suppliers: number;
  total_annual_spend_usd: number;
  data: HighRiskSupplier[];
}

export interface DataQualityIssue {
  Issue_Type: string;
  Rows_Affected: number;
  Treatment: string;
  Source_Owner: string;
}

export interface DataQualityResponse {
  reporting_date: string;
  summary: DashboardSummary["Audit_Quality"];
  issues: DataQualityIssue[];
  affected_records: {
    invalid_scores: Array<{
      Audit_ID: string;
      Supplier_ID: string;
      Audit_Date: string;
      Revision: number;
      Score: number;
      ZT_Findings: number;
      Major_Findings: number;
      Minor_Findings: number;
      Source_Firm: string;
      Score_Valid: boolean;
    }>;
    unknown_suppliers: Array<{
      Audit_ID: string;
      Supplier_ID: string;
      Audit_Date: string;
      Revision: number;
      Score: number;
      ZT_Findings: number;
      Major_Findings: number;
      Minor_Findings: number;
      Source_Firm: string;
      Score_Valid: boolean;
    }>;
  };
}
