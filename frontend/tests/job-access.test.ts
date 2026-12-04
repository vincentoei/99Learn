import { afterEach, expect, test } from "vitest";
import { accessToken, authorizedJob } from "../lib/job-server";

const original = process.env.GENERATION_JOB_SECRET;
afterEach(() => { if (original) process.env.GENERATION_JOB_SECRET=original; else delete process.env.GENERATION_JOB_SECRET; });
test("job capability is scoped to its run and expires", () => {
  process.env.GENERATION_JOB_SECRET="fixture-job-secret-which-is-long-enough";
  const token=accessToken("wrun_test",Math.floor(Date.now()/1000)+60);
  const request=new Request("http://localhost",{headers:{Authorization:`Bearer ${token}`}});
  expect(authorizedJob(request,"wrun_test")).toBe(true);
  expect(authorizedJob(request,"wrun_other")).toBe(false);
  expect(authorizedJob(new Request("http://localhost"),"wrun_test")).toBe(false);
  const expired=accessToken("wrun_test",Math.floor(Date.now()/1000)-1);
  expect(authorizedJob(new Request("http://localhost",{headers:{Authorization:`Bearer ${expired}`}}),"wrun_test")).toBe(false);
});
