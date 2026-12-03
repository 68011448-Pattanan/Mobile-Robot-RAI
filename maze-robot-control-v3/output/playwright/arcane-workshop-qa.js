async page => {
  const failures = [];
  page.on('pageerror', error => failures.push(error.message));
  const choices = {
    'S0 · Left IR pin':'0', 'S1 · Center-left IR pin':'1',
    'S2 · Center IR pin':'2', 'S3 · Center-right IR pin':'3', 'S4 · Right IR pin':'4',
    'Left motor · PWM pin':'5', 'Left motor · IN A pin':'2', 'Left motor · IN B pin':'3',
    'Right motor · PWM pin':'6', 'Right motor · IN A pin':'4', 'Right motor · IN B pin':'7',
    'Back turn angle':'180', 'One full rotation':'360',
    '0° becomes':'F', '90° becomes':'R', '180° becomes':'B', '270° becomes':'L'
  };
  for (const [label,value] of Object.entries(choices)) {
    await page.getByRole('combobox',{name:label,exact:true}).selectOption(value);
  }
  await page.getByText('Open the C++ spellbook · motor values, LSRB & full exercise source',{exact:true}).click();
  const editor = page.getByRole('textbox',{name:'Student Arduino exercises',exact:true});
  let source = await editor.inputValue();
  for (const [turn,pair] of Object.entries({F:'speed, speed',L:'-speed, speed',R:'speed, -speed',B:'speed, -speed'})) {
    source = source.replace(`movement == '${turn}') {\n    return {0, 0}`, `movement == '${turn}') {\n    return {${pair}}`);
  }
  source = source.replace("  // TODO LSRB: inspect available branches in the correct order.\n  return '?';", "  if (left) {\n    return 'L';\n  } else if (straight) {\n    return 'F';\n  } else if (right) {\n    return 'R';\n  } else {\n    return 'B';\n  }");
  await editor.fill(source);
  if (!source.includes('const int IR_CENTER = 2;') || !source.includes('const int IR_RIGHT = 4;') || !source.includes('const int fullTurn = 360;')) throw Error('Guided answers did not update the C++ source');
  await page.getByRole('button',{name:'Compile exercises',exact:true}).click();
  await page.getByText('✓ All nine reduction rules passed',{exact:true}).waitFor();
  await page.getByRole('checkbox',{name:'Instructor confirms the real field matches this layout, dimensions, line width, start heading and finish marker.',exact:true}).check();
  await page.getByRole('button',{name:'Run student simulation',exact:true}).click();
  const exportButton = page.getByRole('button',{name:'Export passed Arduino sketch + path',exact:true});
  await exportButton.waitFor();
  await page.waitForFunction(() => [...document.querySelectorAll('button')].some(b => b.textContent==='Export passed Arduino sketch + path' && !b.disabled));
  await page.getByRole('button',{name:'Pause animation',exact:true}).click();
  if (await page.getByLabel('Star goal',{exact:true}).count() !== 1) throw Error('Missing goal star');
  const [download] = await Promise.all([page.waitForEvent('download'),exportButton.click()]);
  await download.saveAs('maze-robot-control-v3/output/playwright/exported/workshop_robot/workshop_robot.ino');
  await page.getByRole('combobox',{name:'S4 · Right IR pin',exact:true}).selectOption('7');
  if (await exportButton.isEnabled()) throw Error('Changing a pin retained the old certificate');
  await page.getByRole('button',{name:'Run student simulation',exact:true}).click();
  await page.getByText(/Complete: sensor \/ motor pin assignments/).first().waitFor();
  if (await exportButton.isEnabled()) throw Error('Wrong wiring can export');
  await page.getByRole('combobox',{name:'S4 · Right IR pin',exact:true}).selectOption('4');
  await page.getByRole('combobox',{name:'One full rotation',exact:true}).selectOption('180');
  await page.getByRole('button',{name:'Run student simulation',exact:true}).click();
  await page.getByText(/Complete: path reduction blanks/).first().waitFor();
  if (await exportButton.isEnabled()) throw Error('Wrong reduction can export');
  await page.getByRole('combobox',{name:'One full rotation',exact:true}).selectOption('360');
  await page.getByRole('button',{name:'Dashboard',exact:true}).click();
  if (await page.locator('.sensor-grid .sensor').count() !== 5) throw Error('Dashboard does not show five sensors');
  await page.getByRole('button',{name:'Day 2 workshop',exact:true}).click();
  await page.getByRole('button',{name:'Reload saved .ino',exact:true}).click();
  await page.getByRole('combobox',{name:'S0 · Left IR pin',exact:true}).selectOption('-1');
  await page.getByText('Open the C++ spellbook · motor values, LSRB & full exercise source',{exact:true}).click();
  await page.setViewportSize({width:390,height:844});
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth>window.innerWidth);
  if (overflow) throw Error('Mobile page overflows horizontally');
  await page.evaluate(() => window.scrollTo(0,0));
  await page.screenshot({path:'maze-robot-control-v3/output/playwright/arcane-mobile.png'});
  await page.setViewportSize({width:1440,height:1100});
  await page.evaluate(() => window.scrollTo(0,0));
  await page.screenshot({path:'maze-robot-control-v3/output/playwright/arcane-desktop.png'});
  if (failures.length) throw Error(failures.join('\n'));
  return 'PASS: guided pin/reduction edits, compilation, learning/replay, Arduino export, edit invalidation, wrong-answer gating, five sensors, star goal, mobile layout; no physical finish recorded.';
}
