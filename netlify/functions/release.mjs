// Runs on a schedule. When the next approved day's release time has passed,
// it asks Netlify to rebuild the site, and the build adds that day.
// The build writes /data/status.json with "next_due": the next release time, or null.
// BUILD_HOOK_URL is a Netlify build hook, kept in the project's environment variables.

export default async (req, context) => {
  const site = (context?.site?.url || "https://history.stonecityschoolhouse.com").replace(/\/$/, "");
  const hook = Netlify.env.get("BUILD_HOOK_URL");
  if (!hook) {
    console.log("BUILD_HOOK_URL is not set, so nothing can be released.");
    return;
  }

  let status;
  try {
    const res = await fetch(`${site}/data/status.json`, { headers: { "cache-control": "no-cache" } });
    if (!res.ok) throw new Error(`status.json answered ${res.status}`);
    status = await res.json();
  } catch (err) {
    console.log(`Could not read the site's status: ${err}`);
    return;
  }

  const due = status?.next_due ? Date.parse(status.next_due) : NaN;
  if (!Number.isFinite(due)) {
    console.log("No approved day is waiting.");
    return;
  }
  if (Date.now() < due) {
    console.log(`Next release at ${status.next_due}.`);
    return;
  }

  const res = await fetch(hook, { method: "POST", body: "{}" });
  console.log(`Release due since ${status.next_due}. Build hook answered ${res.status}.`);
};

// Minutes 5 and 35 of every hour, UTC. Posts go out on the hour or half hour,
// so the site follows about five minutes later, whatever the season's clock offset.
export const config = { schedule: "5,35 * * * *" };
