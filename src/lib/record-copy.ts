// Interpret supplied list markers without changing the source record's wording.
type RecordCopyBlock =
  | { kind: "paragraph"; text: string }
  | { kind: "list"; items: string[] };

export function recordCopyBlocks(paragraphs: readonly string[]): RecordCopyBlock[] {
  const blocks: RecordCopyBlock[] = [];
  for (const paragraph of paragraphs) {
    if (!paragraph.startsWith("- ")) {
      blocks.push({ kind: "paragraph", text: paragraph });
      continue;
    }
    const items = paragraph.split(/\n(?=- )/).map(line => line.slice(2));
    const previous = blocks.at(-1);
    if (previous?.kind === "list") previous.items.push(...items);
    else blocks.push({ kind: "list", items });
  }
  return blocks;
}
