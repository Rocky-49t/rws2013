import type { MapDef } from '../world/maptypes';
import { airbase } from './airbase';
import { border } from './border';
import { detroit } from './detroit';
import { ashfall, pipeline } from './pipeline';
import { raqhrad } from './raqhrad';
import { riyadh } from './riyadh';
import { tuwaiq } from './tuwaiq';
export const MAPS: Record<string, MapDef> = { airbase, ashfall, border, detroit, pipeline, raqhrad, riyadh, tuwaiq };
