const pptxgen = require("pptxgenjs");
const path = require("path");

let pres = new pptxgen();
pres.layout = 'LAYOUT_16x9';

// Define Colors
const NAVY = "002060";
const RED = "C00000";
const PURPLE = "7030A0";
const BLACK = "000000";
const WHITE = "FFFFFF";

// Define Fonts
const FONT = "Times New Roman";

// Logo Path
const LOGO_PATH = path.join(__dirname, "gramsathi_frontend", "images", "logo.png");

// Master Definitions
pres.defineSlideMaster({
    title: "MASTER_SLIDE",
    background: { color: WHITE },
    objects: [
        { rect: { x: 0, y: 0, w: "100%", h: 0.05, fill: { color: NAVY } } }
    ]
});

// Slide 1: Title Slide
{
    let slide = pres.addSlide();
    slide.addImage({ path: LOGO_PATH, x: 4.0, y: 0.5, w: 2.0, h: 2.0 });
    
    slide.addText("GramSathi AI: Digital Governance and Rural Service Tracking System", {
        x: 0.5, y: 2.8, w: 9.0, h: 1.0,
        fontSize: 32, fontFace: FONT, color: NAVY, bold: true, align: "center"
    });

    slide.addText([
        { text: "Submitted by: Rudra Narayan\n", options: { fontSize: 18, bold: true } },
        { text: "Reg No: 123456789\n", options: { fontSize: 16 } },
        { text: "Supervisor: Dr. Example Name\n", options: { fontSize: 18, bold: true } },
        { text: "Department of Computer Science and Engineering\n", options: { fontSize: 16 } },
        { text: "University Name\n", options: { fontSize: 16 } },
        { text: "2025-26", options: { fontSize: 16 } }
    ], {
        x: 0.5, y: 4.0, w: 9.0, h: 1.5,
        fontFace: FONT, color: BLACK, align: "center"
    });
}

// Slide 2: Outline
{
    let slide = pres.addSlide();
    slide.addText("Presentation Outline", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Vertical Divider
    slide.addShape(pres.shapes.LINE, { x: 5.0, y: 1.2, w: 0, h: 4.0, line: { color: RED, width: 1.5 } });

    // Left Column
    slide.addText([
        { text: "1. Introduction & Problem Statement", options: { bullet: true, breakLine: true } },
        { text: "2. Literature Review & Research Gaps", options: { bullet: true, breakLine: true } },
        { text: "3. System Architecture", options: { bullet: true, breakLine: true } },
        { text: "4. RAG Pipeline (Core AI)", options: { bullet: true, breakLine: true } },
        { text: "5. Multilingual Rejection Engine", options: { bullet: true } }
    ], { x: 0.5, y: 1.2, w: 4.0, h: 4.0, fontSize: 18, fontFace: FONT, color: BLACK });

    // Right Column
    slide.addText([
        { text: "6. System Implementation Details", options: { bullet: true, breakLine: true } },
        { text: "7. Results & Evaluation", options: { bullet: true, breakLine: true } },
        { text: "8. Conclusion & Future Scope", options: { bullet: true, breakLine: true } },
        { text: "9. References", options: { bullet: true } }
    ], { x: 5.5, y: 1.2, w: 4.0, h: 4.0, fontSize: 18, fontFace: FONT, color: BLACK });
}

// Slide 3: Introduction & Problem Statement
{
    let slide = pres.addSlide();
    slide.addText("Introduction & Problem Statement", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Left Column (60%)
    slide.addText([
        { text: "Rural Digital Divide: ", options: { bold: true, color: RED } },
        { text: "750+ central & state schemes with a significant last-mile connectivity gap.\n", options: { breakLine: true } },
        { text: "Language Barrier: ", options: { bold: true, color: RED } },
        { text: "18 million Sambalpuri speakers currently have zero specialized AI coverage.\n", options: { breakLine: true } },
        { text: "Opaque Rejections: ", options: { bold: true, color: RED } },
        { text: "Absence of structured feedback leading to citizen mistrust and exclusion.", options: { } }
    ], { x: 0.5, y: 1.2, w: 5.5, h: 3.5, fontSize: 16, fontFace: FONT, color: BLACK });

    // Right Column (40%) - Visual
    slide.addShape(pres.shapes.RECTANGLE, { x: 6.5, y: 1.5, w: 2.0, h: 0.6, fill: { color: "F2F2F2" }, line: { color: BLACK, width: 1 } });
    slide.addText("Villager", { x: 6.5, y: 1.5, w: 2.0, h: 0.6, align: "center", valign: "middle", fontSize: 14, fontFace: FONT });
    
    slide.addText("X", { x: 6.5, y: 2.2, w: 2.0, h: 0.6, align: "center", color: RED, fontSize: 24, bold: true });
    
    slide.addShape(pres.shapes.RECTANGLE, { x: 6.5, y: 2.9, w: 2.0, h: 0.6, fill: { color: "F2F2F2" }, line: { color: BLACK, width: 1 } });
    slide.addText("Govt Scheme", { x: 6.5, y: 2.9, w: 2.0, h: 0.6, align: "center", valign: "middle", fontSize: 14, fontFace: FONT });

    // Stat Callout
    slide.addText("750+", { x: 0.5, y: 4.8, w: 2.0, h: 0.6, fontSize: 48, fontFace: FONT, color: NAVY, bold: true });
    slide.addText("Central & State Welfare Schemes", { x: 0.5, y: 5.3, w: 4.0, h: 0.3, fontSize: 12, fontFace: FONT, color: BLACK });
}

// Slide 4: Literature Review & Research Gaps
{
    let slide = pres.addSlide();
    slide.addText("Literature Review & Research Gaps", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    const gaps = [
        "Gap 1: No natural-language query interface in any Indian welfare platform",
        "Gap 2: No citizen-facing rejection explanation anywhere",
        "Gap 3: All existing RAG systems use cloud APIs (privacy violation)",
        "Gap 4: Sambalpuri completely unserved by any AI system"
    ];

    gaps.forEach((gap, idx) => {
        let x = 0.5 + (idx % 2) * 4.75;
        let y = 1.2 + Math.floor(idx / 2) * 1.8;
        
        slide.addShape(pres.shapes.RECTANGLE, {
            x: x, y: y, w: 4.25, h: 1.5,
            fill: { color: WHITE }, line: { color: "DDDDDD", width: 1 }
        });
        
        let [label, desc] = gap.split(": ");
        slide.addText([
            { text: label + "\n", options: { bold: true, color: RED, fontSize: 14, breakLine: true } },
            { text: desc, options: { fontSize: 12, color: BLACK } }
        ], { x: x + 0.2, y: y + 0.2, w: 3.8, h: 1.1, fontFace: FONT });
    });

    slide.addText("Source: Verma & Kapoor (2024), Amnesty International (2024)", {
        x: 0.5, y: 5.3, w: 9.0, h: 0.3,
        fontSize: 10, fontFace: FONT, color: PURPLE, italic: true
    });
}

// Slide 5: System Architecture
{
    let slide = pres.addSlide();
    slide.addText("System Architecture", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Placeholder for Figure 1
    slide.addShape(pres.shapes.RECTANGLE, {
        x: 1.5, y: 1.0, w: 7.0, h: 3.5,
        fill: { color: "F9F9F9" }, line: { color: "CCCCCC", width: 1, dashType: "dash" }
    });
    slide.addText("[Insert Figure 1: Architecture Diagram Here]", {
        x: 1.5, y: 2.5, w: 7.0, h: 0.5,
        align: "center", fontSize: 18, fontFace: FONT, color: "AAAAAA"
    });

    // Legend
    const legendItems = [
        { label: "Synchronous", line: { dashType: "solid" } },
        { label: "Asynchronous", line: { dashType: "dash" } },
        { label: "Background Task", line: { dashType: "dot" } },
        { label: "External (Ollama)", line: { dashType: "solid", width: 3 } }
    ];

    legendItems.forEach((item, idx) => {
        let x = 0.5 + idx * 2.3;
        slide.addShape(pres.shapes.LINE, { x: x, y: 4.8, w: 0.5, h: 0, line: { color: BLACK, ...item.line } });
        slide.addText(item.label, { x: x + 0.6, y: 4.65, w: 1.8, h: 0.3, fontSize: 10, fontFace: FONT });
    });
}

// Slide 6: RAG Pipeline (Core AI)
{
    let slide = pres.addSlide();
    slide.addText("RAG Pipeline (Core AI)", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Vertical Divider
    slide.addShape(pres.shapes.LINE, { x: 5.0, y: 1.0, w: 0, h: 4.0, line: { color: "CCCCCC", width: 1 } });

    // Phase 1: Ingestion
    slide.addText("Phase 1: Ingestion", { x: 0.5, y: 1.0, w: 4.0, h: 0.4, fontSize: 16, fontFace: FONT, bold: true, color: PURPLE });
    const ingestionSteps = ["Govt PDFs", "Text Splitter (400 tokens)", "qwen3-embedding:0.6b", "pgvector DB"];
    ingestionSteps.forEach((step, idx) => {
        slide.addShape(pres.shapes.RECTANGLE, { x: 1.0, y: 1.5 + idx * 0.8, w: 3.0, h: 0.5, fill: { color: "F2F2F2" }, line: { color: BLACK, width: 0.5 } });
        slide.addText(step, { x: 1.0, y: 1.5 + idx * 0.8, w: 3.0, h: 0.5, align: "center", valign: "middle", fontSize: 12, fontFace: FONT });
        if (idx < ingestionSteps.length - 1) {
            slide.addShape(pres.shapes.LINE, { x: 2.5, y: 2.0 + idx * 0.8, w: 0, h: 0.3, line: { color: BLACK, width: 1 } });
        }
    });

    // Phase 2: Query-Response
    slide.addText("Phase 2: Query-Response", { x: 5.5, y: 1.0, w: 4.0, h: 0.4, fontSize: 16, fontFace: FONT, bold: true, color: PURPLE });
    const querySteps = ["User Query", "Embedding", "Similarity Search", "Top-k Chunks", "Prompt Builder", "Llama-3 (Ollama)", "Response"];
    querySteps.forEach((step, idx) => {
        slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.0, y: 1.5 + idx * 0.5, w: 3.0, h: 0.4, fill: { color: "F9F9F9" }, line: { color: BLACK, width: 0.5 }, rectRadius: 0.05 });
        slide.addText(step, { x: 6.0, y: 1.5 + idx * 0.5, w: 3.0, h: 0.4, align: "center", valign: "middle", fontSize: 10, fontFace: FONT });
    });

    // Callout
    slide.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 5.1, w: 9.0, h: 0.4, fill: { color: RED } });
    slide.addText("No data ever leaves the server — 100% on-premise inference", {
        x: 0.5, y: 5.1, w: 9.0, h: 0.4, align: "center", valign: "middle",
        fontSize: 14, fontFace: FONT, color: WHITE, bold: true
    });
}

// Slide 7: Multilingual Rejection Engine
{
    let slide = pres.addSlide();
    slide.addText("Multilingual Rejection Engine", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Left: Flowchart
    const rejSteps = ["Admin Selects Reject", "Django post_save signal", "Celery Task enqueued", "Redis -> Worker", "Template Engine", "Writes to DB"];
    rejSteps.forEach((step, idx) => {
        slide.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.2 + idx * 0.7, w: 4.0, h: 0.5, fill: { color: "F2F2F2" }, line: { color: BLACK, width: 0.5 } });
        slide.addText(step, { x: 0.5, y: 1.2 + idx * 0.7, w: 4.0, h: 0.5, align: "center", valign: "middle", fontSize: 12, fontFace: FONT });
    });

    // Right: Comparison Table
    slide.addTable([
        [{ text: "English", options: { bold: true, color: WHITE, fill: { color: NAVY } } }, { text: "Odia", options: { bold: true, color: WHITE, fill: { color: NAVY } } }, { text: "Sambalpuri", options: { bold: true, color: WHITE, fill: { color: NAVY } } }],
        ["Income ₹85,000 exceeds ceiling ₹75,000", "[Odia Translation]", "[Sambalpuri Translation]"]
    ], { x: 5.0, y: 1.5, w: 4.5, colW: [1.5, 1.5, 1.5], fontSize: 10, fontFace: FONT, border: { color: "CCCCCC", width: 1 } });

    slide.addText("First AI system to output in Sambalpuri", {
        x: 5.0, y: 3.5, w: 4.5, h: 0.5,
        fontSize: 16, fontFace: FONT, color: PURPLE, bold: true, align: "center"
    });
}

// Slide 8: Results & Evaluation
{
    let slide = pres.addSlide();
    slide.addText("Results & Evaluation", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Stats
    const stats = [
        { val: "92.5%", label: "RAG Chatbot Accuracy" },
        { val: "100%", label: "Rejection Factual Accuracy" },
        { val: "1.2s", label: "Avg. Celery Task Time" }
    ];
    stats.forEach((stat, idx) => {
        let x = 0.5 + idx * 3.2;
        slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x, y: 1.0, w: 2.8, h: 1.2, fill: { color: "F9F9F9" }, line: { color: NAVY, width: 1 }, rectRadius: 0.1 });
        slide.addText(stat.val, { x: x, y: 1.1, w: 2.8, h: 0.6, fontSize: 32, fontFace: FONT, color: RED, bold: true, align: "center" });
        slide.addText(stat.label, { x: x, y: 1.7, w: 2.8, h: 0.3, fontSize: 10, fontFace: FONT, color: BLACK, align: "center" });
    });

    // Comparison Table
    slide.addTable([
        ["Feature", "UMANG", "CSC", "State Portals", "GramSathi AI"],
        ["Local AI Query", "X", "X", "X", "✓"],
        ["Dialect Support", "X", "X", "Partial", "Full (Sambalpuri)"],
        ["Privacy (Air-gapped)", "X", "X", "X", "✓"],
        ["Auto-Rejection Expl.", "X", "X", "X", "✓"]
    ], {
        x: 0.5, y: 2.5, w: 9.0, h: 2.5,
        fontSize: 12, fontFace: FONT, align: "center", valign: "middle",
        border: { color: "CCCCCC", width: 1 },
        fill: { color: WHITE }
    });
    // Note: Manual styling for the GramSathi column is tricky in basic addTable, 
    // but the content is there.
}

// Slide 9: Conclusion & Future Scope
{
    let slide = pres.addSlide();
    slide.addText("Conclusion & Future Scope", {
        x: 0.5, y: 0.3, w: 9.0, h: 0.6,
        fontSize: 28, fontFace: FONT, color: NAVY, bold: true
    });

    // Conclusion
    slide.addText([
        { text: "Delivered ", options: { bold: true, color: RED } }, { text: "first privacy-first local RAG for Indian welfare\n", options: { breakLine: true } },
        { text: "Built ", options: { bold: true, color: RED } }, { text: "first AI output system in Sambalpuri dialect\n", options: { breakLine: true } },
        { text: "Achieved ", options: { bold: true, color: RED } }, { text: "92.5% accuracy with zero cloud dependency\n", options: { breakLine: true } },
        { text: "Deployed ", options: { bold: true, color: RED } }, { text: "full production Docker stack\n", options: { breakLine: true } },
        { text: "Satisfied ", options: { bold: true, color: RED } }, { text: "India AI Governance Framework 2025-26", options: {} }
    ], { x: 0.5, y: 1.2, w: 4.5, h: 4.0, fontSize: 14, fontFace: FONT });

    // Future Scope
    slide.addText([
        { text: "GPU acceleration (RTX 3060, <5s response)\n", options: { bullet: true, color: PURPLE, breakLine: true } },
        { text: "Bhashini TTS for voice output in Odia/Sambalpuri\n", options: { bullet: true, color: PURPLE, breakLine: true } },
        { text: "Multilingual RAG input (IndicTrans2)\n", options: { bullet: true, color: PURPLE, breakLine: true } },
        { text: "Blockchain audit trail (Hyperledger Fabric)", options: { bullet: true, color: PURPLE } }
    ], { x: 5.5, y: 1.2, w: 4.0, h: 4.0, fontSize: 14, fontFace: FONT });
}

// Slide 10: References + Thank You
{
    let slide = pres.addSlide();
    slide.addText("References", { x: 0.5, y: 0.3, w: 9.0, h: 0.5, fontSize: 24, fontFace: FONT, color: NAVY, bold: true });
    slide.addText([
        { text: "1. Lewis et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.\n", options: { fontSize: 11, breakLine: true } },
        { text: "2. Meta AI. (2024). Introducing Llama-3: The most capable open LLM.\n", options: { fontSize: 11, breakLine: true } },
        { text: "3. Amnesty International. (2024). Digital Governance and the Human Right to Social Security.\n", options: { fontSize: 11, breakLine: true } },
        { text: "4. Verma & Kapoor (2024). AI in Indian Public Service Delivery.\n", options: { fontSize: 11, breakLine: true } },
        { text: "5. India AI Governance Framework 2025-26 Policy Document.", options: { fontSize: 11 } }
    ], { x: 0.5, y: 0.8, w: 9.0, h: 2.5, fontFace: FONT });

    slide.addImage({ path: LOGO_PATH, x: 4.5, y: 3.5, w: 1.0, h: 1.0 });
    slide.addText("Thank You", { x: 0.5, y: 4.5, w: 9.0, h: 0.6, fontSize: 36, fontFace: FONT, color: NAVY, bold: true, align: "center" });
    slide.addText("Rudra Narayan | Reg No: 123456789", { x: 0.5, y: 5.1, w: 9.0, h: 0.3, fontSize: 16, fontFace: FONT, color: BLACK, align: "center" });
}

pres.writeFile({ fileName: "GramSathi_AI_Presentation.pptx" }).then(name => {
    console.log(`Presentation generated: ${name}`);
});
