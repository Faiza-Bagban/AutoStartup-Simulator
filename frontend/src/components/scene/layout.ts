import type { AgentId } from "@/lib/types";

export interface AgentNodeConfig {
  id: AgentId;
  label: string;
  position: [number, number, number];
  color: string;
  radius: number;
}

// Cohesive blue -> violet -> cyan palette (no scattered hues). CEO sits center, the other
// four are arranged around it so connection lines read as a clear hub-and-spoke swarm.
export const AGENT_LAYOUT: AgentNodeConfig[] = [
  { id: "ceo", label: "CEO", position: [0, 0.1, 0], color: "#a78bfa", radius: 0.62 },
  { id: "cmo", label: "CMO", position: [2.3, 0.7, -0.4], color: "#60a5fa", radius: 0.42 },
  { id: "cto", label: "CTO", position: [-2.3, 0.7, -0.4], color: "#22d3ee", radius: 0.42 },
  { id: "cfo", label: "CFO", position: [1.5, -1.3, 1.1], color: "#818cf8", radius: 0.42 },
  { id: "investor", label: "Investor", position: [-1.5, -1.3, 1.1], color: "#c084fc", radius: 0.42 },
];

export const CEO_NODE = AGENT_LAYOUT[0];
export const SPOKE_NODES = AGENT_LAYOUT.slice(1);
