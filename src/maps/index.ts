import type { MapDef } from '../world/maptypes';
import { airbase } from './airbase';
import { border } from './border';
import { raqhrad } from './raqhrad';
import { tuwaiq } from './tuwaiq';
export const MAPS: Record<string, MapDef> = { airbase, border, raqhrad, tuwaiq };
