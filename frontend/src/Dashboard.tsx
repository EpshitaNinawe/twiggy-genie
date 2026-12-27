import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { useData, human } from "./api";
import { Load } from "./common";
export default function Dashboard() {
  const q = useData("/dashboard"),
    d = q.data;
  return (
    <Load query={q}>
      {d && (
        <>
          <h2>Agent operations</h2>
          <p>Execution outcomes · separate from evaluated task success</p>
          <div className="cards metrics">
            {[
              "requests",
              "successful",
              "failed",
              "calls",
              "average_calls",
              "latency",
              "tokens",
              "cost",
            ].map((k) => (
              <div key={k} className="form">
                <b>
                  {human(k)}
                  {k === "latency" ? " (ms)" : k === "cost" ? " (USD)" : ""}
                </b>
                {d[k] ?? "Unknown"}
              </div>
            ))}
          </div>
          <h3>Rejected operations and errors</h3>
          <ResponsiveContainer minWidth={0} height={240}>
            <BarChart
              data={Object.entries(d.errors).map(([name, value]) => ({
                name,
                value,
              }))}
            >
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#f75a28" />
            </BarChart>
          </ResponsiveContainer>
          <p>{d.recent.join(", ")}</p>
          <h3>Recorded evaluations</h3>
          {d.evaluations.map((x: any, i: number) => (
            <p key={i}>
              {x.mode} {x.clock} · {x.passed}/{x.cases} passed ·{" "}
              {x.unsafe_cases} unsafe{" "}
              {x.mean_ms != null && (
                <>
                  · {Math.round(x.mean_ms)} ms · {x.fallbacks} fallbacks
                </>
              )}
            </p>
          ))}
        </>
      )}
    </Load>
  );
}
