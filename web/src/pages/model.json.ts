import type { APIRoute } from "astro";
import { isiModel } from "../lib/aset.ts";

export const GET: APIRoute = () =>
  new Response(isiModel, { headers: { "Content-Type": "application/json" } });
