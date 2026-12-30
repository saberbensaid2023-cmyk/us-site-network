(() => {
  const form = document.querySelector("#roof-form");
  const results = document.querySelector("#results");
  const quoteResult = document.querySelector("#quote-result");
  const number = (id) => Number(document.querySelector(id).value);
  const fmt = (value, digits = 0) => new Intl.NumberFormat("en-US", { maximumFractionDigits: digits }).format(value);
  const footprintLabel = document.querySelector("#footprint").closest("label");
  const footprintHelp = footprintLabel.querySelector("small");
  const pitchInput = document.querySelector("#pitch");
  const updateMeasurementPrompt = () => {
    const knownSurface = pitchInput.value === "0";
    footprintLabel.firstChild.nodeValue = knownSurface ? "Known roof surface area " : "Horizontal roof footprint ";
    footprintHelp.textContent = knownSurface
      ? "Enter the measured sloped roof surface area. Do not enter the building footprint in this mode."
      : "Use the plan or measurement of the building's horizontal roof footprint, not the lot size.";
  };
  pitchInput.addEventListener("change", updateMeasurementPrompt);
  updateMeasurementPrompt();

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const footprint = number("#footprint");
    const pitchRise = number("#pitch");
    const wastePercent = number("#waste");
    const quoteRaw = document.querySelector("#quote").value.trim();
    let result;
    try {
      result = window.RoofScopeCalculator.calculateRoof({ footprint, pitchRise, wastePercent });
    } catch (error) {
      return;
    }

    document.querySelector("#surface").textContent = fmt(result.roofSurfaceSqFt) + " sq ft";
    document.querySelector("#adjusted").textContent = fmt(result.adjustedAreaSqFt) + " sq ft";
    document.querySelector("#squares").textContent = fmt(result.roofingSquares, 2);
    window.lastRoofingSquares = result.roofingSquares;
    document.querySelector("#formula").textContent =
      "Calculation: " + fmt(footprint) + (pitchRise === 0 ? " sq ft measured roof surface" : " sq ft horizontal footprint") + " × " + result.pitchMultiplier.toFixed(3) +
      " pitch factor × " + (1 + wastePercent / 100).toFixed(2) + " waste factor.";
    if (quoteRaw !== "" && Number(quoteRaw) >= 0) {
      const quote = Number(quoteRaw);
      quoteResult.hidden = false;
      quoteResult.textContent = "Your quote works out to $" + fmt(quote / result.roofingSquares, 2) +
        " per roofing square, based on the measurements and waste allowance above. This is arithmetic only — not a market-price or fairness assessment.";
    } else {
      quoteResult.hidden = true;
      quoteResult.textContent = "";
    }
    results.hidden = false;
    results.scrollIntoView({ behavior: "smooth", block: "nearest" });
  });

  document.querySelector("#reset").addEventListener("click", () => {
    form.reset();
    updateMeasurementPrompt();
    results.hidden = true;
    quoteResult.hidden = true;
    window.lastRoofingSquares = undefined;
  });

  const comparisonCategories = [
    {id:"tearoff",label:"Existing roof removal & disposal"},{id:"underlayment",label:"Underlayment / water protection"},
    {id:"shingles",label:"Shingles or roof covering"},{id:"flashing",label:"Flashing / valleys / penetrations"},
    {id:"ventilation",label:"Roof ventilation"},{id:"decking",label:"Decking repair allowance"},
    {id:"permits",label:"Permits / inspections"},{id:"cleanup",label:"Cleanup / final debris removal"},{id:"warranty",label:"Workmanship warranty"}
  ];
  const comparisonRows=document.querySelector("#comparison-rows"), comparisonResults=document.querySelector("#comparison-results");
  const statusOptions=[["unclear","Unclear / not stated"],["included","Included"],["excluded","Excluded"],["na","Not applicable"]];
  comparisonCategories.forEach(category=>{
    const row=document.createElement("tr"), heading=document.createElement("th");heading.scope="row";heading.textContent=category.label;row.appendChild(heading);
    ["a","b"].forEach(side=>{
      const cell=document.createElement("td"),status=document.createElement("select");cell.dataset.label=side==="a"?"Quote A":"Quote B";
      status.id="item-"+side+"-"+category.id+"-status";status.setAttribute("aria-label",category.label+" status in quote "+side.toUpperCase());
      statusOptions.forEach(([value,label])=>{const option=document.createElement("option");option.value=value;option.textContent=label;status.appendChild(option);});
      const amount=document.createElement("input");amount.id="item-"+side+"-"+category.id+"-amount";amount.type="number";amount.min="0";amount.max="100000000";amount.step="0.01";amount.placeholder="Separate $";amount.setAttribute("aria-label",category.label+" separately listed amount in quote "+side.toUpperCase());
      cell.append(status,amount);row.appendChild(cell);
    });comparisonRows.appendChild(row);
  });
  document.querySelector("#compare-button").addEventListener("click",()=>{
    const nameA=document.querySelector("#quote-a-name").value.trim(),nameB=document.querySelector("#quote-b-name").value.trim();
    const rawA=document.querySelector("#quote-a-total").value,rawB=document.querySelector("#quote-b-total").value;
    const totalA=Number(rawA),totalB=Number(rawB),squares=window.lastRoofingSquares;
    const rawSquaresA=document.querySelector("#quote-a-squares").value.trim();
    const rawSquaresB=document.querySelector("#quote-b-squares").value.trim();
    const squaresA=rawSquaresA===""?squares:Number(rawSquaresA);
    const squaresB=rawSquaresB===""?squares:Number(rawSquaresB);
    const needsCalculatorQuantity=rawSquaresA===""||rawSquaresB==="";
    if(!nameA||!nameB||rawA===""||rawB===""||(needsCalculatorQuantity&&(!Number.isFinite(squares)||squares<=0))||!Number.isFinite(squaresA)||squaresA<=0||!Number.isFinite(squaresB)||squaresB<=0){comparisonResults.hidden=false;comparisonResults.textContent="Enter both quote names and totals, plus a valid positive roof quantity for each quote. If either quantity is left blank, calculate the roof quantity above to use it as the default.";return;}
    const makeItems=side=>comparisonCategories.map(category=>{const raw=document.querySelector("#item-"+side+"-"+category.id+"-amount").value;return{id:category.id,status:document.querySelector("#item-"+side+"-"+category.id+"-status").value,amount:raw===""?null:Number(raw)};});
    let result;try{result=window.RoofScopeQuoteComparison.compareQuotes({quoteA:{name:nameA,total:totalA,items:makeItems("a")},quoteB:{name:nameB,total:totalB,items:makeItems("b")},roofingSquares:squares,roofingSquaresA:squaresA,roofingSquaresB:squaresB,categories:comparisonCategories});}
    catch(error){comparisonResults.hidden=false;comparisonResults.textContent="Please check that both quote totals and item amounts are valid non-negative numbers.";return;}
    comparisonResults.replaceChildren();const summary=document.createElement("div");summary.className="comparison-summary";
    [[nameA,result.pricePerSquareA,result.roofingSquaresA],[nameB,result.pricePerSquareB,result.roofingSquaresB]].forEach(([name,value,quantity])=>{const card=document.createElement("article"),title=document.createElement("strong"),amount=document.createElement("span");title.textContent=name;amount.textContent="$"+fmt(value,2)+" per roofing square ("+fmt(quantity,2)+" squares)";card.append(title,amount);summary.appendChild(card);});
    comparisonResults.appendChild(summary);
    if(result.roofingSquaresDiffer){const measurementNote=document.createElement("p");measurementNote.className="comparison-note";measurementNote.textContent="The contractors' roof quantities differ ("+fmt(result.roofingSquaresA,2)+" vs. "+fmt(result.roofingSquaresB,2)+" squares). Ask both to confirm the same measured roof area and waste allowance before comparing totals; per-square figures use each quote's own quantity.";comparisonResults.appendChild(measurementNote);}
    const heading=document.createElement("h3");heading.textContent="Items that need a closer look";comparisonResults.appendChild(heading);
    const changed=result.differences.filter(item=>item.statusDiffers||item.amountDiffers),unclear=result.differences.filter(item=>item.statusA==="unclear"||item.statusB==="unclear");
    if(!changed.length){const note=document.createElement("p");note.textContent="No differences were entered for the listed work items. Check the original written quotes to confirm each detail.";comparisonResults.appendChild(note);}
    changed.forEach(item=>{const line=document.createElement("p"),status=item.statusDiffers?"Status: "+item.statusA+" vs. "+item.statusB+". ":"",amount=item.amountDiffers?"Separately listed amounts: $"+fmt(item.amountA,2)+" vs. $"+fmt(item.amountB,2)+".":"";line.textContent=item.label+" — "+status+amount;comparisonResults.appendChild(line);});
    const note=document.createElement("p");note.className="comparison-note";note.textContent=unclear.length+" item(s) are marked unclear in at least one quote. Ask for written clarification; unclear does not mean excluded.";comparisonResults.append(note);
    comparisonResults.hidden=false;comparisonResults.scrollIntoView({behavior:"smooth",block:"nearest"});
  });

})();
