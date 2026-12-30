(function (root) {
"use strict";
function compareQuotes({quoteA,quoteB,roofingSquares,categories}) {
 if (!Number.isFinite(roofingSquares)||roofingSquares<=0) throw new RangeError("Roofing squares must be greater than zero.");
 for (const q of [quoteA,quoteB]) { if (!q||typeof q.name!=="string"||!q.name.trim()) throw new TypeError("Each quote needs a name."); if(!Number.isFinite(q.total)||q.total<0) throw new RangeError("Quote totals must be valid non-negative amounts."); if(!Array.isArray(q.items)) throw new TypeError("Quote items must be an array."); }
 if(!Array.isArray(categories)||!categories.length) throw new TypeError("At least one comparison category is required.");
 const a=new Map(quoteA.items.map(x=>[x.id,x])), b=new Map(quoteB.items.map(x=>[x.id,x]));
 const differences=categories.map(c=>{const x=a.get(c.id)||{status:"unclear",amount:null},y=b.get(c.id)||{status:"unclear",amount:null};const ax=Number.isFinite(x.amount)?x.amount:null,by=Number.isFinite(y.amount)?y.amount:null;return{id:c.id,label:c.label,statusDiffers:x.status!==y.status,amountDiffers:ax!==null&&by!==null&&Math.abs(ax-by)>.005,statusA:x.status,statusB:y.status,amountA:ax,amountB:by};});
 return {pricePerSquareA:quoteA.total/roofingSquares,pricePerSquareB:quoteB.total/roofingSquares,totalDifference:quoteA.total-quoteB.total,differences};
}
if(typeof module!=="undefined"&&module.exports)module.exports={compareQuotes};
root.RoofScopeQuoteComparison={compareQuotes};
})(typeof globalThis!=="undefined"?globalThis:this);
