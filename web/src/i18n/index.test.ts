import { detectLanguage } from ".";

test.each<[string[], string]>([
  [["es-AR"], "es-AR"],
  [["es"], "es-AR"],
  [["ES-es", "en-US"], "es-AR"],
  [["en-GB", "es-AR"], "en"],
  [["fr-FR", "es-MX"], "es-AR"],
  [["fr-FR"], "en"],
  [["est"], "en"],
  [[], "en"],
])("detects %j as %s", (languages, expected) => {
  expect(detectLanguage(languages)).toBe(expected);
});
