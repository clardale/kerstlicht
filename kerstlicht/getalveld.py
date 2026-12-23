"""Wie in een getalveld 1.250 typt, bedoelt 1250. De browser leest dat als 1,25, en dan rekent de pagina stil met een verkeerd getal.

Dit script luistert als eerste mee met elk getalveld en zet de punt voor duizend weg terwijl je typt. Drie cijfers na de punt
of komma is hier altijd duizend; 0,285 begint met een nul en blijft staan. In een klein veld (maximum onder 100, zoals kilo's of
een stroomprijs) blijft 1,250 gewoon 1,25. Een browser in een andere taal gooit
de komma weg (45,50 werd 4550): komt de komma niet aan, dan zetten we een punt. Gemeten op 23 december 2026, zie bedrijf/dossier/invoerproef-23dec.
"""

DUIZENDPUNT = (
    "(function(){var bezig=0,komma=0;document.addEventListener('beforeinput',function(e){"
    "if(bezig||e.target.type!=='number'||e.data!==',')return;e.preventDefault();bezig=1;komma=0;"
    "document.execCommand('insertText',false,',');if(!komma)document.execCommand('insertText',false,'.');bezig=0},true);"
    "document.addEventListener('input',function(e){komma=1;var x=e.target;if(x.type!=='number')return;"
    r"var m=/^([1-9]\d*)\.(\d{3})(\d\d)?$/.exec(x.value);if(!m)return;"
    "var w=m[1]+m[2]+(m[3]?'.'+m[3]:'');if(x.max===''||+x.max>=100||+w<=+x.max)x.value=w},true)})();"
)
