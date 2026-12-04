import { createHash, createHmac, timingSafeEqual } from "node:crypto";

export function jobSecret() {
  const secret = process.env.GENERATION_JOB_SECRET;
  if (!secret || secret.length < 32)
    throw new Error("Durable generation is not configured.");
  return secret;
}
export function backendOrigin() {
  return process.env.BACKEND_URL ?? "http://127.0.0.1:8000";
}
export function requestHash(request: unknown) {
  return createHash("sha256").update(JSON.stringify(request)).digest("hex");
}
export function startToken(key: string) {
  return createHmac("sha256", jobSecret()).update(`start:${key}`).digest("hex");
}
export function accessToken(id: string, expires: number) {
  return `${expires}.${createHmac("sha256", jobSecret()).update(`${id}:${expires}`).digest("hex")}`;
}
export function authorizedJob(request: Request, id: string) {
  const supplied =
    request.headers.get("authorization")?.replace(/^Bearer /, "") ?? "";
  const expires = Number(supplied.split(".")[0]);
  if (
    !Number.isSafeInteger(expires) ||
    expires <= Date.now() / 1000 ||
    expires > Date.now() / 1000 + 86401
  )
    return false;
  const expected = accessToken(id, expires);
  return (
    supplied.length === expected.length &&
    timingSafeEqual(Buffer.from(supplied), Buffer.from(expected))
  );
}
