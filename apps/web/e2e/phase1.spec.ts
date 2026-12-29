import { expect, test } from "@playwright/test";

test("Phase 1 E2E: catalogue filter, Monaco workspace, draft autosave, reload & reset", async ({
  page,
}) => {
  test.setTimeout(60_000);
  await page.goto("/");
  const targetLink = page.getByRole("link", { name: /Pair Sum Indices/i });
  await expect(targetLink).toBeVisible({ timeout: 15_000 });

  await page.getByLabel("Difficulty filter").selectOption("hard");
  await expect(targetLink).toBeHidden();
  await page.getByLabel("Difficulty filter").selectOption("");

  await page.getByPlaceholder("Search by title or slug...").fill("Pair Sum");
  await expect(targetLink).toBeVisible();

  await targetLink.click();
  await expect(page).toHaveURL(/\/questions\/pair-sum-indices$/);
  await expect(page.getByRole("heading", { name: "Pair Sum Indices" })).toBeVisible();

  const editorLines = page.locator(".monaco-editor .view-lines");
  await expect(editorLines).toBeVisible({ timeout: 30_000 });

  const marker = "// e2e-draft-marker";
  await editorLines.click();
  await page.keyboard.type(`${marker}\n`);
  await expect(page.getByText("Saved")).toBeVisible({ timeout: 5_000 });

  const langSelect = page.getByLabel("Language");
  await langSelect.selectOption("python");
  await expect(editorLines).toContainText("pair_sum_indices");

  await langSelect.selectOption("java");
  await expect(editorLines).toContainText(marker);

  await page.reload();
  await expect(editorLines).toBeVisible({ timeout: 30_000 });
  await expect(editorLines).toContainText(marker);

  await page.locator("section").getByRole("button", { name: "Reset" }).click();
  await expect(page.getByText("Saved")).toBeVisible({ timeout: 5_000 });
  await expect(editorLines).not.toContainText(marker);
});

