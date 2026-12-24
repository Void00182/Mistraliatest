import { useState } from "react";
import { createFileRoute, redirect } from "@tanstack/react-router";
import { useQuery, useQueryClient } from "@tanstack/react-query";

import { useAppName } from "@/app-name";
import { unwrap } from "@/api/unwrap";
import {
  chooseStyle,
  createProduction,
  decideFinal,
  decideScript,
  getProduction,
} from "@/api/generated/sdk.gen";

const Home = () => {
  const appName = useAppName();
  const queryClient = useQueryClient();
  const [executionId, setExecutionId] = useState<string | null>(null);
  const [theme, setTheme] = useState("");
  const [duration, setDuration] = useState(60);
  const [style, setStyle] = useState("");
  const [provider, setProvider] = useState("");
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState<string | null>(null);

  const { data: production } = useQuery({
    queryKey: ["production", executionId],
    enabled: executionId !== null,
    queryFn: () =>
      unwrap(
        getProduction({
          path: { execution_id: executionId! },
          throwOnError: true,
        })
      ),
    refetchInterval: (query) =>
      query.state.data?.status === "running" ? 2000 : false,
  });

  const run = async (action: () => Promise<unknown>) => {
    setError(null);
    try {
      await action();
      if (executionId) {
        await queryClient.invalidateQueries({
          queryKey: ["production", executionId],
        });
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "La requête a échoué.");
    }
  };

  const start = () =>
    run(async () => {
      const created = await unwrap(
        createProduction({
          body: { theme, duration_seconds: duration },
          throwOnError: true,
        })
      );
      setExecutionId(created.execution_id);
    });

  const stage = production?.stage;
  const status = production?.status;

  return (
    <main className="mx-auto flex min-h-full max-w-3xl flex-col gap-6 p-8">
      <header>
        <p className="text-sm text-gray-500">Production assistée par cinq agents</p>
        <h1 className="text-3xl font-semibold">{appName}</h1>
      </header>

      <section className="flex flex-col gap-3 rounded-lg border p-4">
        <label className="flex flex-col gap-1">
          <span className="text-sm font-medium">Thème de l’histoire</span>
          <textarea
            className="rounded border p-2"
            value={theme}
            onChange={(event) => setTheme(event.target.value)}
            placeholder="Ex. un chat qui découvre Roblox"
            rows={3}
          />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-sm font-medium">Durée en secondes</span>
          <input
            className="rounded border p-2"
            type="number"
            min={15}
            max={180}
            value={duration}
            onChange={(event) => setDuration(Number(event.target.value))}
          />
        </label>
        <button
          className="rounded bg-black px-4 py-2 text-white disabled:opacity-50"
          disabled={theme.trim().length < 3}
          onClick={start}
          type="button"
        >
          Lancer la production
        </button>
      </section>

      {error ? <p className="text-red-600">{error}</p> : null}

      {executionId ? (
        <section className="flex flex-col gap-4">
          <p className="text-sm text-gray-500">
            Exécution {executionId} · {status ?? "chargement"} · {stage ?? ""}
          </p>

          {production?.script ? (
            <section className="flex flex-col gap-2">
              <h2 className="text-xl font-semibold">Scénario</h2>
              <pre className="whitespace-pre-wrap rounded bg-gray-100 p-3">
                {production.script}
              </pre>
              {stage === "script_review" ? (
                <div className="flex gap-2">
                  <button
                    className="rounded bg-black px-3 py-2 text-white"
                    onClick={() =>
                      run(() =>
                        decideScript({
                          path: { execution_id: executionId! },
                          body: { approved: true },
                          throwOnError: true,
                        })
                      )
                    }
                    type="button"
                  >
                    Approuver le scénario
                  </button>
                  <button
                    className="rounded border px-3 py-2"
                    onClick={() =>
                      run(() =>
                        decideScript({
                          path: { execution_id: executionId! },
                          body: { approved: false, feedback },
                          throwOnError: true,
                        })
                      )
                    }
                    type="button"
                  >
                    Demander une révision
                  </button>
                  <input
                    className="min-w-0 flex-1 rounded border p-2"
                    value={feedback}
                    onChange={(event) => setFeedback(event.target.value)}
                    placeholder="Commentaires facultatifs"
                  />
                </div>
              ) : null}
            </section>
          ) : null}

          {production?.options ? (
            <section className="flex flex-col gap-2">
              <h2 className="text-xl font-semibold">Styles et outils proposés</h2>
              <pre className="whitespace-pre-wrap rounded bg-gray-100 p-3">
                {production.options}
              </pre>
              {stage === "style_review" ? (
                <div className="flex flex-col gap-2">
                  <input
                    className="rounded border p-2"
                    value={style}
                    onChange={(event) => setStyle(event.target.value)}
                    placeholder="Style choisi, par ex. Roblox cartoon"
                  />
                  <input
                    className="rounded border p-2"
                    value={provider}
                    onChange={(event) => setProvider(event.target.value)}
                    placeholder="Fournisseur choisi"
                  />
                  <button
                    className="rounded bg-black px-3 py-2 text-white disabled:opacity-50"
                    disabled={!style.trim() || !provider.trim()}
                    onClick={() =>
                      run(() =>
                        chooseStyle({
                          path: { execution_id: executionId! },
                          body: { style, provider },
                          throwOnError: true,
                        })
                      )
                    }
                    type="button"
                  >
                    Valider le style et générer
                  </button>
                </div>
              ) : null}
            </section>
          ) : null}

          {production?.video_url ? (
            <section className="flex flex-col gap-2">
              <h2 className="text-xl font-semibold">Vidéo générée</h2>
              <video className="w-full" controls src={production.video_url} />
              <a
                className="text-blue-600 underline"
                href={production.video_url}
                target="_blank"
                rel="noreferrer"
              >
                Ouvrir la vidéo
              </a>
            </section>
          ) : null}

          {production?.analysis ? (
            <section className="flex flex-col gap-2">
              <h2 className="text-xl font-semibold">Analyse</h2>
              <pre className="whitespace-pre-wrap rounded bg-gray-100 p-3">
                {production.analysis}
              </pre>
            </section>
          ) : null}

          {stage === "final_review" ? (
            <div className="flex gap-2">
              <button
                className="rounded bg-black px-3 py-2 text-white"
                onClick={() =>
                  run(() =>
                    decideFinal({
                      path: { execution_id: executionId! },
                      body: { approved: true },
                      throwOnError: true,
                    })
                  )
                }
                type="button"
              >
                Valider la vidéo finale
              </button>
              <button
                className="rounded border px-3 py-2"
                onClick={() =>
                  run(() =>
                    decideFinal({
                      path: { execution_id: executionId! },
                      body: { approved: false, feedback },
                      throwOnError: true,
                    })
                  )
                }
                type="button"
              >
                Refuser la vidéo
              </button>
            </div>
          ) : null}

          {production?.error ? <p className="text-red-600">{production.error}</p> : null}
        </section>
      ) : null}
    </main>
  );
};

export const Route = createFileRoute("/")({
  beforeLoad: ({ context }) => {
    const to = context.landingPath();

    if (to !== undefined && to !== "" && to !== "/") {
      throw redirect({ href: to });
    }
  },
  component: Home,
});
