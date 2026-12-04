import type { NextConfig } from "next";
import { withWorkflow } from "workflow/next";
const backendUrl = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";
const config: NextConfig = {
  poweredByHeader: false,
  devIndicators: false,
  experimental: { proxyTimeout: 95_000 },
  async rewrites() {
    return {
      fallback: [
        { source: "/api/:path*", destination: `${backendUrl}/api/:path*` },
      ],
    };
  },
};
export default withWorkflow(config);
