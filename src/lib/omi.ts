// Official residential rent ranges per OMI zone (Agenzia Entrate),
// first half of 2026, in EUR per m² per month.

import bologna from './data/omi/bologna-2026-1.json';
import milano from './data/omi/milano-2026-1.json';
import roma from './data/omi/roma-2026-1.json';

export interface OmiZone {
  code: string;
  name: string;
  band: string;
  min: number;
  max: number;
}

export interface OmiCity {
  city: string;
  semester: string;
  zones: OmiZone[];
}

export const CITIES: OmiCity[] = [bologna, milano, roma];

/** The zone's rent range, or undefined if the city or zone is unknown. */
export function marketRangeFor(city: string, zoneCode: string): { min: number; max: number } | undefined {
  const zone = CITIES.find((c) => c.city === city)?.zones.find((z) => z.code === zoneCode);
  return zone ? { min: zone.min, max: zone.max } : undefined;
}
