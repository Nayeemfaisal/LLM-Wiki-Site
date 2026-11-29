"""Build the final internship report and its legible scientific figures.
Requires python-docx, reportlab and PyMuPDF. All paths are relative to the package.
"""
from pathlib import Path
import json,math
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.pdfgen import canvas
import pymupdf as fitz

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/'research_source'
ASSETS=ROOT/'assets'
OUT=ROOT/'documents'
ASSETS.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
SHA='4937f0dd4047d061ce1ea8367e8fd27e6dc23817'
GITHUB='https://github.com/Nayeemfaisal/LLM-Wiki-Site/blob/'+SHA+'/'
REFS=[
('R1','TH Augsburg research profile','https://www.tha.de/en/research/'),
('R2','TH Augsburg profile of Prof Dr Fiorentino Valerio Conte','https://www.tha.de/International/International-Office/Prof.-Dr.-conte.html'),
('R3','Consolidated research outcome',GITHUB+'six-month-outcome/index.html'),
('R4','Source audit procedure',GITHUB+'weekly/2026-09-08/source-audit-protocol/index.html'),
('R5','Local API and worker README',GITHUB+'demo-api-hpc/README.md'),
('R6','Structural EIS intake implementation',GITHUB+'demo-api-hpc/eis_intake.py'),
('R7','Local CSV worker implementation',GITHUB+'demo-api-hpc/worker.py'),
('R8','CALB package summary and manifest',GITHUB+'calb/data/summary.json'),
('R9','Finite range KK screening configuration and summary',GITHUB+'cross-dataset/data/kramer_kronig_validation_summary.json'),
('R10','KK diagnostic breakdown',GITHUB+'cross-dataset/data/kramer_kronig_diagnostics.json'),
('R11','Frozen Cambridge validation configuration',GITHUB+'cross-dataset/data/frozen_cambridge_validation_config.json'),
('R12','Cambridge one shot validation results',GITHUB+'cross-dataset/data/cambridge_validation_results.json'),
('R13','Public modelling demonstration code',GITHUB+'cross-dataset/data/demo_pipeline_code_bundle.py'),
('R14','Bounded demonstration results',GITHUB+'cross-dataset/data/demo_pipeline_results.json'),
('R15','Local handoff execution manifest',GITHUB+'cross-dataset/data/demo_handoff_run_manifest.json'),
('R16','External dataset qualification',GITHUB+'external-validation/index.html'),
('R17','Structured API handoff record and metadata validator',GITHUB+'okf/api-hpc-demo.md'),
('R18','Dated weekly research record',GITHUB+'weekly/index.html'),
('R19','CALB professor report and analysis boundaries',GITHUB+'calb/03_Professor_Report/calb_l148n58a_professor_report.html'),
('R20','Pulse diagnostics and augmentation method review',GITHUB+'literature/2026-10-13-pulse-diagnostics-and-ts-augmentation/index.html')]

def figure(name,draw):
 p=ASSETS/(name+'.pdf');c=canvas.Canvas(str(p),pagesize=(600,255));c.setFillColorRGB(1,1,1);c.rect(0,0,600,255,fill=1,stroke=0);c.setFillColorRGB(0,0,0);draw(c);c.save();d=fitz.open(p);d[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(ASSETS/(name+'.png'))
def quality(c):
 c.setFont('Helvetica-Bold',13);c.drawString(18,235,'Configured EIS consistency screen by dataset')
 rows=[('Cambridge',20581,20594),('Panasonic',31,33),('RADAR4KIT',66,456),('Stanford',182,182),('Molicell',101,101)]
 for i,(label,n,total) in enumerate(rows):
  y=195-i*34;c.setFillColorRGB(0,0,0);c.setFont('Helvetica',11);c.drawString(18,y,label);c.setFillColorRGB(.9,.9,.9);c.rect(120,y-3,280,15,fill=1,stroke=0);c.setFillColorRGB(.12,.12,.12);c.rect(120,y-3,280*n/total,15,fill=1,stroke=0);c.drawString(420,y,f'{n:,} / {total:,} ({100*n/total:.2f}%)')
 c.setFont('Helvetica',10);c.drawString(18,15,'Pass fraction is quality metadata. It does not measure prediction accuracy.')
def cambridge(c):
 c.setFont('Helvetica-Bold',13);c.drawString(18,235,'Frozen Cambridge prediction RMSE')
 for i,(label,val) in enumerate([('Training mean',1.1390269531133854),('Locked KNN blend',1.1200309137511784)]):
  y=165-i*65;c.setFillColorRGB(0,0,0);c.setFont('Helvetica',11);c.drawString(18,y,label);c.setFillColorRGB(.55 if i==0 else .15,.55 if i==0 else .15,.55 if i==0 else .15);c.rect(140,y-5,320*val/1.35,28,fill=1,stroke=0);c.setFillColorRGB(0,0,0);c.drawString(465,y,f'{val:.5f} ohm')
 c.setStrokeColorRGB(.6,.6,.6);c.line(140,58,460,58);c.setFont('Helvetica',9)
 for v in [0,.3,.6,.9,1.2]:x=140+320*v/1.35;c.line(x,55,x,61);c.drawCentredString(x,42,f'{v:.1f}')
 c.setFont('Helvetica',10);c.drawString(18,15,'Lower RMSE is better. Overall reduction 1.67%; required margin 5%.')
def fixture(c):
 c.setFont('Helvetica-Bold',13);c.drawString(18,235,'Synthetic EIS fixture used for software intake checks')
 xs=[.031,.038,.066,.104,.168];ys=[.004,.011,.032,.071,.124];left,bottom,w,h=75,50,460,155
 c.setStrokeColorRGB(.2,.2,.2);c.line(left,bottom,left+w,bottom);c.line(left,bottom,left,bottom+h);c.setFont('Helvetica',9)
 for v in [0,.05,.1,.15,.2]:x=left+w*v/.2;c.line(x,bottom-3,x,bottom);c.drawCentredString(x,bottom-17,f'{v:.2f}')
 for v in [0,.05,.1,.15]:y=bottom+h*v/.15;c.line(left-3,y,left,y);c.drawRightString(left-8,y-3,f'{v:.2f}')
 pts=[(left+w*x/.2,bottom+h*y/.15) for x,y in zip(xs,ys)]
 for a,b in zip(pts,pts[1:]):c.line(*a,*b)
 for x,y in pts:c.circle(x,y,3,fill=1,stroke=0)
 c.setFont('Helvetica',11);c.drawCentredString(315,15,'Real impedance (ohm)');c.saveState();c.translate(18,125);c.rotate(90);c.drawCentredString(0,0,'Negative imaginary impedance (ohm)');c.restoreState()
figure('eis_quality',quality);figure('cambridge_rmse',cambridge);figure('synthetic_eis_fixture',fixture)

D=Document();sec=D.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=Inches(.78);sec.bottom_margin=Inches(.7);sec.left_margin=sec.right_margin=Inches(.85)
for style in D.styles:
 if style.type==1:
  style.font.name='Arial';style.font.color.rgb=RGBColor(0,0,0)
normal=D.styles['Normal'];normal.font.size=Pt(11);normal.paragraph_format.line_spacing=1.12;normal.paragraph_format.space_after=Pt(7);normal.paragraph_format.space_before=Pt(6)
for name,size in [('Title',25),('Subtitle',15),('Heading 1',16),('Heading 2',12)]:
 st=D.styles[name];st.font.name='Arial';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0);st.paragraph_format.space_after=Pt(10);st.paragraph_format.space_before=Pt(10)
D.styles['Title'].paragraph_format.space_before=Pt(0)
D.core_properties.title='Final internship report on battery time series data engineering and scientific evaluation';D.core_properties.author='Nayeem Faisal';D.core_properties.subject='TH Augsburg internship 16 June to 30 November 2026'
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=footer.add_run('Nayeem Faisal | THA internship | ');r.font.size=Pt(8)
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');footer._p.append(f)

def para(t,bold=False):
 p=D.add_paragraph();r=p.add_run(t);r.bold=bold;return p
def heading(t,level=1):return D.add_paragraph(t,'Heading '+str(level))
def page(title):D.add_page_break();heading(title)
def table(headers,rows,widths):
 t=D.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 for cell,w in zip(t.rows[0].cells,widths):cell.width=Inches(w)
 for i,h in enumerate(headers):t.rows[0].cells[i].text=h
 for vals in rows:
  cells=t.add_row().cells
  for i,(cell,val) in enumerate(zip(cells,vals)):cell.text=str(val);cell.width=Inches(widths[i])
 for ri,row in enumerate(t.rows):
  trpr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trpr.append(cant)
  if ri==0:
   repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
  for ci,cell in enumerate(row.cells):
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tcPr=cell._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    v=OxmlElement('w:'+edge);v.set(qn('w:val'),'single');v.set(qn('w:sz'),'4');v.set(qn('w:color'),'D9D9D9');b.append(v)
   tcPr.append(b);marg=OxmlElement('w:tcMar')
   for edge in ['top','left','bottom','right']:
    v=OxmlElement('w:'+edge);v.set(qn('w:w'),'85');v.set(qn('w:type'),'dxa');marg.append(v)
   tcPr.append(marg)
   shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E6E6E6' if ri==0 else ('F7F7F7' if ri%2==0 else 'FFFFFF'));tcPr.append(shade)
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=1.05
    for run in p.runs:run.font.size=Pt(9.2);run.bold=ri==0
 return t
def fig(name,caption):
 D.add_picture(str(ASSETS/(name+'.png')),width=Inches(6.7));p=D.add_paragraph(caption);p.paragraph_format.space_after=Pt(10)
 for r in p.runs:r.font.size=Pt(9);r.italic=True

def urlparagraph(label,url):
 p=D.add_paragraph();r=p.add_run(label+' ');r.bold=True
 h=OxmlElement('w:hyperlink');rid=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True);h.set(qn('r:id'),rid);rr=OxmlElement('w:r');pr=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'17');pr.append(sz);rr.append(pr);tx=OxmlElement('w:t');tx.text=url;rr.append(tx);h.append(rr);p._p.append(h)

if (ASSETS/'tha-logo.png').exists():
 p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;p.add_run().add_picture(str(ASSETS/'tha-logo.png'),width=Inches(2.2))
D.add_paragraph('Final internship report','Title');D.add_paragraph('Battery time series data engineering and scientific evaluation','Subtitle')
para('Nayeem Faisal',True);para('International Information Systems\nTechnische Hochschule Augsburg')
para('Scheduled internship period 16 June to 30 November 2026\nReporting date 24 November 2026\nPrepared for review by Prof. Dr. Fiorentino Valerio Conte')
heading('Summary',2)
para('The internship work addressed the preparation, quality review and evaluation of heterogeneous battery measurements. The practical outputs comprise source audits, a local API and CSV worker, read-only electrochemical impedance spectroscopy intake, and linked research documentation. These outputs support a traceable processing route and a clearer decision about which measurements can support a scientific comparison.')
para('The shared research record reports 264 CALB manifest entries and an EIS consistency screen in which 20,961 of 21,366 rows passed the configured residual threshold. A frozen Cambridge evaluation lowered overall prediction RMSE by 1.67%, below the required 5% margin. Both impedance components improved, but the strongly negative R-squared values and limited transfer results prevent a general prediction claim. Further work should prioritise experimentally matched measurements, predeclared quality rules and independent evaluation before increasing model complexity. [R3, R8-R12]')

page('1 Introduction and research setting')
para('This report documents the technical work and research interpretation associated with the TH Augsburg internship scheduled from 16 June to 30 November 2026. The reporting date is 24 November 2026. It explains the research task, the processing procedure, the methods visible in the source record, the numerical outcomes and the remaining scientific scope. The report concerns battery time-series, impedance and relaxation-time analysis. It does not combine these findings with the separate bachelor thesis on remaining useful life prediction.')
heading('Institutional context',2)
para('Technische Hochschule Augsburg, officially Technical University of Applied Sciences Augsburg in English, conducts applied research and development with academic and external partners. Its battery-research context includes testing and modelling of lithium-ion batteries. Prof. Dr. Fiorentino Valerio Conte works in this area. The institution provides the setting for the data-engineering and research work described here. [R1-R2]')
heading('Contribution and attribution',2)
para('My documented internship work focused on source auditing, the local processing and intake route, and the organisation of technical research information. The report also evaluates numerical artifacts from the shared project record. CALB analyses, frozen configurations and external-test results retain their source attribution. Their inclusion here does not assign sole authorship of all experiments or datasets to the report author.')
para('The numerical findings refer to the preserved public repository state at commit '+SHA+', dated 28 October 2026. Separate checks of the published local intake and worker code were reproduced on 24 November 2026 for this submission. Their inputs are synthetic software fixtures, and their purpose is to verify code behaviour. The distinction between historical findings and these later checks is maintained throughout the report.')
heading('Report organisation',2)
para('Sections 2 to 10 explain the task, data, implementation and evaluation methods. Sections 11 to 14 interpret the results and future work. The handoff section describes the submitted source files. The appendices provide the weekly work allocation and a supervisor review and signature page after the complete report.')

page('2 Research task and objectives')
para('Battery datasets often record different aspects of the same physical system in separate files. Time-series measurements contain voltage, current, time and temperature during cycling, pulses or rest. Electrochemical impedance spectroscopy, abbreviated EIS, records a complex electrical response across frequency. A distribution of relaxation times, abbreviated DRT, is an inverse representation used to investigate processes over different time scales. Connecting these sources requires an evidenced relationship between measurements, not simply a matching filename.')
para('The engineering objective was to prepare inspectable source information and a local processing route. This included preserving provenance, examining schemas and units, implementing structural intake checks and organising results for review. The scientific question examined in the frozen supervised scaffold was whether time-domain features could predict measured fixed-grid EIS more accurately than a simple training-mean baseline. [R3-R6, R11]')
table(['Work area','Technical objective'],[
('Source qualification','Record origin, identifiers, units and the reason to accept, hold or reject a candidate.'),
('Local implementation','Separate API submission, worker execution, status and stored output.'),
('EIS intake','Check structure without modifying raw files or implying physical validity.'),
('Evaluation','Preserve training and holdout roles and report baseline comparisons and failure findings.'),
('Knowledge handoff','Link readable findings with dated sources and structured metadata.')],[1.45,5.25])
para('The broader research direction includes modern ML and time-series learning. The accessible implementation and result artifacts support a narrower set of claims: data preparation, local software, nearest-neighbour baseline evaluation and method review. A validated transformer, LLM or universal TS-to-EIS system is not established by these records. [R3, R11-R14, R20]')
para('For the Cambridge test, the predeclared support criterion required at least 5% lower overall RMSE than the locked global training-target mean, with lower RMSE for both the real and negative-imaginary impedance components. This rule provides a testable standard for interpreting the observed improvement. [R11]')

page('3 Data inventory and provenance')
para('The source record distinguishes package coverage, model-training data and evaluation data. These roles must remain separate because they determine which results can count as independent evidence. A row in a feature-target matrix is not necessarily an independent cell or experiment. Repeated observations from one cell should not be treated as independent experimental replicates. [R8, R11-R14]')
table(['Record','Size or coverage','Role'],[
('CALB package','264 manifest entries, 11 processed cells, 8 protocols','Measurement context and internal comparisons'),
('Panasonic plus RADAR4KIT','33 plus 456 rows, 489 training rows','Frozen supervised scaffold training'),
('Stanford','182 rows','Development evaluation with outcomes already seen'),
('Cambridge','20,594 scored rows across 88 cells','Whole-dataset frozen holdout'),
('Molicell demo subset','30 scoring rows with 120 training rows','Separate bounded software demonstration'),
('Synthetic EIS CSV','5 rows','Structural software fixture'),
('Synthetic battery CSV','6 rows','Local CSV worker fixture')],[1.3,2.45,2.95])
para('Provenance records should identify the raw source, its licence where applicable, the source file checksum, cell identifier, temperature, state of charge, protocol, units and test boundaries. A raw input should remain unchanged. Derived files should record the source and transformation so that an output can be traced back to the measurement context. [R4]')
para('The submission preserves the curated public research repository and its attribution. Some public artifacts redact local paths or reference external datasets and computing resources. The submission therefore contains the available public source and evidence files; it is not a copy of every original laboratory acquisition or private computing environment.')
para('The repository index contains 824 public files classified as 205 reports, 160 figures, 204 data files, 238 documents and 17 code files. The complete source archive also retains tracked repository configuration files. The number of indexed files describes repository coverage, not a count of independent experiments.')

page('4 ETL and measurement matching procedure')
para('The extract, transform and load procedure begins with source qualification. Files are inspected in a read-only manner to establish their format, origin and available metadata. A source audit records both useful properties and unresolved questions. This prevents a candidate from being promoted to a training or validation dataset merely because it contains many rows. [R4]')
heading('Schema and units',2)
para('The common information needed for time-domain analysis includes time, current, voltage and temperature. EIS intake uses frequency and real and imaginary impedance. Inspecting these columns involves checking numerical values and the unit conventions before any transformation. Conversions should retain a source-to-output mapping rather than silently overwriting the raw record. [R4-R6]')
heading('State aware pairing',2)
para('A shared cell identifier supports an association between files. To establish a measurement pair, the audit also needs state of charge, temperature, ageing or cycle state, protocol and measurement timing. These conditions matter because impedance can change while cell identity remains constant. A condition-level association cannot automatically serve as a supervised time-series-to-EIS target. [R3-R4]')
para('The A123 audit identified a common cell index across 71 indexed cells, but left the event-level relationship unresolved. The LFP audit recorded 82,052 COS rows and differences in channel and test timing. These findings are useful for defining an adapter and identifying missing metadata, even when they prevent a stronger scientific join. [R18]')
heading('Stored outputs',2)
para('The local route stores manifests, quality reports and JSON results separately from the raw input. Each result should retain enough context to identify what was processed and why it was accepted or held. The practical research output is an explicit decision trail: source inspection, schema notes, matching evidence, intake report and result interpretation. [R4-R7]')
para('The public code supports parts of this route directly, especially CSV inspection and local job handling. Broader adapter designs and matching criteria remain documentation or work-package artifacts unless their implementation and execution are separately evidenced. This distinction keeps a specification from being reported as an executed experiment.')

page('5 Local API and worker implementation')
para('The local prototype separates the control interface from the processing script. A client submits a small battery-processing job through FastAPI. The API creates a job identifier and directory, stores status and invokes a local Python worker. The worker writes JSON output, which the API exposes through status and result endpoints. [R5-R7]')
table(['Step','Implemented operation'],[
('Submit','POST /jobs accepts an input CSV reference.'),
('Store','Create the job directory and status record.'),
('Execute','Call the local worker through the Python subprocess route.'),
('Summarise','Read CSV and calculate row count, min, max and mean values.'),
('Retrieve','GET /jobs/{id} and GET /jobs/{id}/result return stored status and output.')],[1.1,5.6])
para('The worker is a CSV summary demonstration. It is separate from the supervised EIS prediction script discussed later. Successful job handling establishes the software control flow; it does not establish accurate prediction of a battery property.')
heading('Reproduced worker check',2)
para('The published worker function was executed on sample_battery.csv on 24 November 2026. The sample contains six synthetic rows. The resulting current mean is -0.75 A, the voltage mean is 3.6667 V and the temperature mean is 25.1167 degrees C. The values below are calculated from that fixture, rather than new laboratory measurements.')
table(['Field','Minimum','Maximum','Mean'],[
('Current in A','-1.2','0.0','-0.7500'),('Voltage in V','3.640','3.702','3.6667'),('Temperature in degrees C','25.0','25.2','25.1167')],[2.2,1.5,1.5,1.5])
para('The original handoff manifest records local demo and smoke-test success, while remote_connection_verified is false. Replacing the local worker call with a scheduler command such as sbatch is a documented extension point. A real VM or HPC run requires its own connection, scheduler and execution evidence. [R15]')

page('6 Structural EIS intake and reproduced checks')
para('The intake function expects frequency_hz, z_real_ohm and z_imag_ohm. It parses numeric values, checks finiteness, rejects nonpositive frequencies and reports missing columns, duplicate frequencies and ordering. Its structural-ready flag requires valid rows without invalid entries and a strictly ascending or descending frequency sequence. The function reads the source CSV without modifying it. [R6]')
fig('synthetic_eis_fixture','Figure 1 Synthetic five-row EIS input fixture. The plot illustrates the software test input and does not represent an experimental validation dataset. Source sample_eis.csv and intake code [R6].')
table(['Case reproduced on 24 November','Observed result','Structural ready'],[
('Original synthetic sample','5 valid rows, 0 invalid rows','True'),('Duplicate frequency added','1 duplicate, strict ordering fails','False'),('Nonfinite real impedance inserted','1 invalid row','False'),('Required real impedance column removed','Missing z_real_ohm','False')],[2.6,2.75,1.35])
para('These checks demonstrate the expected response to specific software inputs. They do not verify Kramers-Kronig consistency, a DRT inversion, physical causality or model transfer. Structural intake is the first screening layer. Scientific quality and predictive evaluation require additional procedures. [R6, R9]')

page('7 Scientific EIS quality control')
para('The recorded scientific screen examines fixed-grid EIS targets using a finite-range RC-basis Kramers-Kronig consistency procedure. It inspects a normalised residual and records row-level and dataset-level outcomes. The configured residual limit is 0.08. The source explicitly treats the result as advisory quality metadata and states that it did not retune models or revise already-scored validation verdicts. [R9-R10]')
fig('eis_quality','Figure 2 Dataset-level counts for the configured EIS consistency screen. Bar lengths show pass fractions. Counts come from the diagnostic JSON [R10].')
para('Across 21,366 checked rows, 20,961 pass and 405 fail, giving a pass fraction of 98.10%. This aggregate is dominated by Cambridge, where 20,581 of 20,594 rows pass. RADAR4KIT contributes 390 of the 405 failures and has only 66 passing rows out of 456 in this diagnostic. The overall pass rate therefore conceals a weak group among development targets. [R9-R10]')
para('A consistency screen can identify target-quality concerns without establishing a unique DRT interpretation or an accurate predictor. DRT work also needs reconstruction checks, residual analysis, regularisation sensitivity, stability and uncertainty evidence. The CALB professor report describes a stronger combined EIS and time-domain inverse method as further work, rather than a completed combined-DRT implementation. [R19]')
para('The next frozen evaluation should declare in advance whether quality failures are advisory or exclusionary. Removing holdout rows after inspecting their prediction scores would change the evaluation and weaken its independence. [R10-R11]')

page('8 CALB analysis package')
para('The CALB package organises 264 manifest entries across 11 processed cells, eight protocols and three temperatures: 10, 25 and 40 degrees C. These counts describe processed coverage, not 264 independently validated experiments or a universal mapping between time-domain and impedance measurements. [R8]')
table(['Protocol group','Recorded protocol names'],[
('Slow cycling','C20_Charge and C20_Discharge'),('Drive profiles','DV_UDDS, DV_US06 and DV_WLTP'),('Impedance','EIS_test'),('Pulse characterisation','HPPC_1C and HPPC_C3')],[1.7,5.0])
para('The analysis compares time-series-derived representations with measured-EIS and DRT information under the recorded conditions. Original project figures examine voltage alignment, shape agreement and differences across relaxation times. These figures support inspection of condition-dependent behaviour. Their existence alone does not establish that every time-series record has a scientifically valid impedance target. [R19]')
para('The professor report characterises the first slice as a dataset and bridge-validation package. It discusses joint fitting of EIS and pulse data through a regularised nonnegative inverse problem as a stronger method to attempt next. This report therefore separates the completed package and comparisons from that proposed combined-DRT extension. [R19]')
para('The complete source archive contains the CALB manifest, summary, reports and original figures, including the Section 11 time-series-versus-EIS comparison. Keeping these originals available allows a reviewer to inspect axes, units and the accompanying limitations at full resolution.')

page('9 Feature preparation and estimator')
para('The public modelling code forms time-domain features without reading target-side EIS values. Derived features include voltage difference, voltage range, voltage coefficient of variation, current-load measures and charge-throughput combinations. Numeric values are coerced explicitly and records with incomplete targets are removed in the bounded demonstration. [R13]')
para('Two example feature definitions are:')
para('delta_V = V_end - V_start\nCV_V = std(V) / abs(mean(V))',True)
para('The demonstration wraps median imputation and standard scaling in a scikit-learn preprocessing pipeline. The model is fitted on training rows, and the same fitted transformation is used for scoring. Fitting preprocessing on the holdout would leak information about the evaluation data into the training process. [R13]')
heading('Fixed grid targets',2)
para('The frozen Cambridge configuration predicts real and negative imaginary impedance on ten frequencies: 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20 and 40 Hz. This gives 20 output dimensions. The configuration specifies linear interpolation over log10 frequency within the measured range. It does not authorise extrapolation outside the measured frequency interval. [R11]')
heading('KNN model and baseline',2)
para('The baseline predicts the global training-target mean. The recorded estimator combines this baseline with nearest-neighbour regression:')
para('Y_hat = (1 - alpha) * mean_train + alpha * KNN(X)',True)
para('For the frozen Cambridge test, the selected configuration uses five neighbours and alpha = 0.4. The bounded demonstration uses a separate configuration with three neighbours and alpha = 0.2. These are different experiments and should not be combined into a single success claim. The estimator is KNN regression; it is not a trained LLM or deep learning model. [R11, R13-R14]')

page('10 Evaluation design and error metrics')
para('The frozen supervised scaffold trains on 489 rows from Panasonic and RADAR4KIT. Stanford is development evaluation with outcomes already seen. Cambridge is a whole-dataset holdout with 20,594 scored rows across 88 cells. Its feature columns, frequency grid, blend parameter and data roles were fixed before scoring. The configuration prohibits changing those settings after reviewing Cambridge outcomes while continuing to call the result clean validation. [R11-R12]')
para('The public metric implementation calculates overall RMSE by flattening all target errors. Real and negative-imaginary component errors are also calculated separately. It reports MAE, bias, per-target RMSE and a uniform-average R-squared value. [R13]')
para('RMSE = sqrt(mean((Y_hat - Y)^2))',True)
para('RMSE carries the same unit as impedance here, ohm. Lower error is preferable under the same evaluation definition. An improvement relative to a training-mean baseline does not by itself establish useful absolute predictive accuracy. R-squared and the component errors help qualify that interpretation.')
heading('Predeclared decision rules',2)
table(['Verdict','Recorded decision condition'],[
('External support','At least 5% lower overall RMSE and lower error for both impedance components.'),('Partial support','Lower overall RMSE, but the required margin or component condition fails.'),('No support','Overall RMSE equals or exceeds the locked baseline.'),('Blocked or inconclusive','No complete target rows, a schema or join failure, or execution failure prevents scoring.')],[1.6,5.1])
para('Evaluation rows can share cells, protocols or acquisition conditions. They should not be treated as independent samples when estimating uncertainty. A future evaluation should report cell-level errors and confidence intervals using an appropriate independent split, alongside the aggregate matrix metrics. This is a proposed extension, not an already completed uncertainty study.')

page('11 Cambridge results and interpretation')
para('The one-shot Cambridge record reports an overall baseline RMSE of 1.139026953 ohm and model RMSE of 1.120030914 ohm. The relative improvement is 1.6677%, conventionally rounded to 1.67%. Both components improve, but the overall reduction is below the predeclared 5% margin. The recorded verdict is partial support. [R12]')
fig('cambridge_rmse','Figure 3 Frozen Cambridge overall RMSE. The improvement remains below the required support margin. Source validation results [R12].')
table(['Metric','Training mean','Locked model'],[
('Overall RMSE in ohm','1.13903','1.12003'),('Real RMSE in ohm','1.46770','1.44054'),('Negative imaginary RMSE in ohm','0.66380','0.65863'),('R squared uniform average','-14.5801','-14.1513')],[2.8,1.95,1.95])
para('The strongly negative R-squared values show that the small relative improvement should not be described as strong predictive performance. The result narrows what the scaffold currently supports. It is a supervised fixed-grid EIS evaluation, separate from validation of the unchanged CALB rule. [R11-R12]')

page('12 Bounded demonstration and external qualification')
para('The bounded demonstration uses 120 development training rows and 30 held-back Molicell rows. Its three-neighbour model contributes 20% of the prediction, with the training-target mean contributing 80%. Median imputation and standard scaling precede the estimator. The source states explicitly that this demonstration does not create a new validation claim. [R13-R14]')
table(['Bounded demonstration metric','Baseline','Model'],[
('Overall RMSE in ohm','0.009208604','0.007976748'),('MAE in ohm','0.006881670','0.005611176'),('R squared uniform average','-49.2019','-32.9456')],[3.0,1.85,1.85])
para('The lower RMSE establishes a measured comparison under this bounded setup. Its negative R-squared and restricted sample keep the conclusion narrow. It cannot be substituted for the Cambridge support test or presented as broad battery-model transfer. [R14]')
heading('Separate fixed rule qualification',2)
table(['External source','Runnable fixed rule rows','Recorded conclusion'],[
('CALCE','0','Blocked or inconclusive'),('RADAR4KIT','456','No support for unchanged rule'),('Stanford','182','No support for unchanged rule'),('Panasonic','33','No support for unchanged rule')],[1.45,2.25,3.0])
para('These checks concern the separate fixed CALB rule. The appropriate source report identifies failures to beat the relevant baseline or a blocked input. Its quality-pass definitions must not be conflated with the KK diagnostic counts in Section 7. A final LiFePO4 check used only a global-mean negative control because no learned model was freeze-ready, and therefore supplies no support for a learned pipeline. [R3, R16]')

page('13 Structured knowledge and research handoff')
para('The knowledge-organisation work links readable research pages to small structured records. Example Markdown frontmatter includes type, title, resource, tags and timestamp fields. The public metadata validator checks parseable frontmatter and a required type field. This is a narrow structural test of the knowledge record, not a semantic correctness test of scientific statements. [R17]')
para('The structured API handoff record describes job submission, local worker execution, stored JSON output and the future scheduler replacement point. Linking this record to the source audits and dataset criteria makes the implementation easier to inspect and pass to another researcher. The dated weekly record supplies additional context about how decisions and candidate priorities developed. [R5, R17-R18]')
para('The LLM and deep learning strand includes literature review of pulse-relaxation diagnostics and time-series augmentation. The accessible records do not establish a validated trained LLM, transformer or deep learning TS-to-EIS model. These ideas remain method-review directions or candidates for later controlled evaluation. They should not be described as completed predictive outcomes. [R20]')
heading('Professional learning reflected in the work',2)
para('The work required separating a valid file from a scientifically valid measurement, distinguishing cell-level association from state-level matching and reporting a baseline comparison even when the result failed a target. It also required preserving error messages, source references and limits instead of hiding them behind an aggregate pass rate. These practices make subsequent research decisions more defensible.')
para('The handoff benefits from an explicit ownership boundary. Local implementation and documentation are described as internship work. CALB comparisons, frozen configurations and cross-dataset numerical outcomes remain shared project evidence with original attribution. The report and presentation use that distinction consistently.')

page('14 Limitations and further research scope')
para('The main limitation is measurement compatibility. A common cell ID does not prove that a time-series segment and EIS spectrum describe the same state. Channel, timing, temperature, SOC and protocol differences can invalidate a supervised target even when ingestion works. More rows do not resolve that mismatch. [R3-R4]')
para('A second limitation is target quality. The KK diagnostic shows that the favourable overall pass fraction hides a weak RADAR4KIT development group. The recorded threshold is a finite-range screen, and a passing result does not establish unique DRT peaks or remove the need for reconstruction and uncertainty checks. [R9-R10, R19]')
para('A third limitation is predictive transfer. The Cambridge scaffold misses the declared support margin and has strongly negative R-squared. Separate fixed-rule external checks also record no support or blocked outcomes. These findings justify a narrower next experiment rather than a universal model claim. [R12, R16]')
para('The next experimental design should collect pulse and EIS measurements on the same cell at documented SOC, temperature and ageing state. A frozen manifest should identify the measurement pair, units, source checksum and test role. Quality thresholds, sign conventions, exclusions and baseline methods should be declared before the next holdout is scored.')
para('Independent evaluation should reserve complete cells or a genuinely independent matched dataset, report component and cell-level errors and examine uncertainty. Richer models, including time-series deep learning, can then be compared with simple baselines under the same contract. A joint regularised EIS and pulse inverse problem is a further methodological option identified in the CALB report, and requires its own implementation and validation. [R19-R20]')
para('Remote execution remains a separate engineering extension. A real VM or HPC deployment needs verified access, an actual scheduler job, execution logs, a stored result and a reproducible rerun. Local smoke-test success cannot replace that evidence. [R15]')

page('15 Conclusions and submitted artifacts')
para('The internship work provides a local processing and intake route, source-audit procedures and a structured research handoff. The scientific contribution of the assessed record is also its explicit boundary: the data and model evidence show where matching, quality and external transfer remain insufficient. The Cambridge result is partial support under the frozen rule, and the bounded demonstration remains a software example.')
para('For the next researcher, the most useful result is a clear route to the next controlled study: qualify a matched source, freeze the quality and evaluation contract, compare with baselines and preserve the full artifact trail. The source archive allows the grader to inspect the code, original reports, data summaries and figures that support this report.')
table(['Submitted component','Purpose'],[
('Final internship report PDF and DOCX','Printable report with a final supervisor signature page and an editable source.'),('Scientific presentation PDF and PPTX','Institute-focused talk with editable slides and speaking notes.'),('Research source directory','Preserved tracked public repository snapshot with original attribution.'),('Evidence catalog and index','Human-readable references plus a machine-readable file list.'),('Reproduction scripts and outputs','Local synthetic intake and worker checks reproduced on 24 November 2026.'),('Build sources and checksums','Report and presentation authoring sources and SHA-256 integrity records.')],[2.15,4.55])
heading('Reproduction and review',2)
para('Open the report and presentation directly without running code. For the local software check, run reproduction/run_checks.py from the extracted package with Python 3. It imports the preserved intake and worker functions, creates test files under reproduction/generated and writes the observed reports. These checks use the bundled synthetic CSV files and do not require remote computing access.')
para('The modelling code bundle is a public reading and handoff artifact. Some original model-run inputs and environment paths are external or redacted. The submitted metrics are therefore historical frozen results, not a claim that the complete original training environment can be recreated from the public code bundle alone. [R13-R15]')

page('References')
para('Repository references identify the preserved snapshot '+SHA+'. The source index and evidence catalog provide additional file-level links. Institutional pages supply research context. Web references were reviewed during preparation on 24 November 2026.')
for code,label,url in REFS:urlparagraph('['+code+'] '+label,url)

weeks=json.loads((ROOT/'source_build/weeks.json').read_text())
for start in range(0,24,12):
 page('Appendix weekly work allocation '+str(start+1)+' to '+str(start+12))
 if start==0:
  para('All 24 work packages carry the author completion confirmation dated 13 November 2026. The week ranges preserve the original allocation, including work reported complete ahead of its allocated period. They do not certify exact completion dates or constitute a verified working-hours record. Source-linked entries have a dated record. Author-confirmed entries retain the author confirmation. [R18]')
 rows=[]
 for w in weeks[start:start+12]:
  label='W'+str(w['number']).zfill(2)+'\n'+w['range'].replace('–','-')
  evidence='Source linked' if w['evidence']=='Source-linked' else 'Author confirmed'
  rows.append([label,w['workload']['title'].replace('&','and'),w['workload']['deliverable']+'\nEvidence: '+evidence])
 table(['Week allocation','Work package','Deliverable and evidence status'],rows,[1.25,2.05,3.4])
 if start==12:para('The reporting date precedes the scheduled end of the internship. The final signature below provides space for review of the report; the allocated weeks are not substituted for an official completion certificate.')

page('Supervisor review and signature')
para('Final internship report on battery time series data engineering and scientific evaluation',True)
para('Author Nayeem Faisal\nProgramme International Information Systems\nInstitution Technische Hochschule Augsburg\nScheduled internship period 16 June to 30 November 2026\nReporting date 24 November 2026')
para('For review by',True)
para('Prof. Dr. Fiorentino Valerio Conte')
para('Review comments or required corrections')
for _ in range(3):para('____________________________________________________________')
para('')
para('Place and date  ____________________________________________________________')
para('')
para('')
para('Supervisor signature  ____________________________________________________________')
para('Prof. Dr. Fiorentino Valerio Conte')
para('')
para('Student signature and date  ______________________________________________________')
para('Nayeem Faisal')
for element in [D.styles.element,D.element]:
 for border in list(element.iter(qn('w:pBdr'))):border.getparent().remove(border)
D.save(OUT/'THA_Final_Internship_Report.docx')
print('Created',OUT/'THA_Final_Internship_Report.docx')
