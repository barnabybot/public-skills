#!/usr/bin/env node
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const HERE = dirname(fileURLToPath(import.meta.url));

function resolveEntry(candidate) {
  if (!candidate) return null;
  const full = resolve(candidate);
  if (!existsSync(full)) return null;
  const stat = statSync(full);
  if (stat.isFile()) return full;
  if (stat.isDirectory()) {
    const nested = join(full, 'dist', 'pele.js');
    if (existsSync(nested) && statSync(nested).isFile()) return nested;
  }
  return null;
}

function resolvePelePath() {
  const envPath = (process.env.PELE_MODULE_PATH || '').trim();
  if (envPath) {
    const resolved = resolveEntry(envPath);
    if (!resolved) {
      throw new Error(
        `Pele not found at PELE_MODULE_PATH (${envPath}). Point PELE_MODULE_PATH at pele/dist/pele.js or unset it.`,
      );
    }
    return resolved;
  }
  const localCandidates = [
    join(HERE, 'node_modules', 'pele', 'dist', 'pele.js'),
    join(HERE, '..', 'node_modules', 'pele', 'dist', 'pele.js'),
  ];
  for (const candidate of localCandidates) {
    const resolved = resolveEntry(candidate);
    if (resolved) return resolved;
  }
  try {
    const globalRoot = execFileSync('npm', ['root', '-g'], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    }).trim();
    const globalEntry = resolveEntry(join(globalRoot, 'pele', 'dist', 'pele.js'));
    if (globalEntry) return globalEntry;
  } catch {
  }
  throw new Error(
    'Pele is optional and was not found. Set PELE_MODULE_PATH to pele/dist/pele.js, install the pele package for Node, or rerun with --mmd-only.',
  );
}

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      'font-family': { type: 'string' },
      'font-mono': { type: 'string' },
      json: { type: 'boolean' },
    },
  });
  const pelePath = resolvePelePath();
  const pele = await import(pathToFileURL(pelePath).href);
  const source = positionals[0]
    ? readFileSync(positionals[0], 'utf8')
    : readFileSync(0, 'utf8');
  if (!source.trim()) {
    throw new Error('Empty Mermaid input passed to pele_render.mjs.');
  }
  const options = {
    limit: 1_000_000,
    outputLimit: 8_000_000,
    maxEdges: 10_000,
    links: false,
    images: false,
    padding: 24,
  };
  if (values['font-family']) options.fontFamily = values['font-family'];
  if (values['font-mono']) options.fontFamilyMono = values['font-mono'];
  const rendered = pele.render(source, options);
  if (values.json) {
    process.stdout.write(
      `${JSON.stringify({
        svg: rendered.svg,
        width: rendered.width,
        height: rendered.height,
        pele_path: pelePath,
      })}\n`,
    );
  } else {
    process.stdout.write(rendered.svg);
  }
}

main().catch(err => {
  process.stderr.write(`${err.message}\n`);
  process.exitCode = 1;
});
