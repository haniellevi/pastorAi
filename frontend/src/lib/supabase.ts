import { createClient } from "@supabase/supabase-js";

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || "";
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || "";

if (!supabaseUrl) {
  console.warn(
    "Aviso: NEXT_PUBLIC_SUPABASE_URL não está configurada no ambiente."
  );
}

if (!supabaseAnonKey) {
  console.warn(
    "Aviso: NEXT_PUBLIC_SUPABASE_ANON_KEY não está configurada no ambiente."
  );
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey);
