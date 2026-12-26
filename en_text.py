# -*- coding: utf-8 -*-
"""English translation of the 1226 K=4 revised Chinese manuscript (paragraph by paragraph).

Keys are paragraph indices in `NatureCommunications论文中文底稿_1226K4主模型修订版.docx`.
`{S}` marks a citation superscript slot; the builder substitutes the original
superscript runs (same text, same order) taken from the Chinese paragraph, so the
reference numbering and positions cannot drift during translation.
All numbers are translated verbatim; `16_english_version.py` audits numeric tokens
paragraph by paragraph against the Chinese source.
"""

EN = {}

EN[0] = (
    "Association of residential environmental quality with depressive symptom trajectories among "
    "short-sleeping middle-aged and older adults: a prospective cohort study based on CHARLS 2011\u20132015"
)
EN[1] = "Han Zuojun\u00b9, Chen Li\u00b9,*"
EN[2] = (
    "\u00b9 School of Psychology, Northwest Normal University; Gansu Provincial Key Laboratory of "
    "Behavioral and Mental Health; Mental Health Education Service Center, Lanzhou, China"
)
EN[3] = "Correspondence: Chen Li"
EN[4] = "Abstract"

EN[5] = (
    "Associations between sleep problems and depressive symptoms in middle-aged and older adults are well "
    "established, but whether adverse residential environments are associated with depressive symptom "
    "trajectories in the high-risk short-sleeping population still lacks prospective cohort evidence. Using "
    "three waves (2011, 2013 and 2015) of the China Health and Retirement Longitudinal Study (CHARLS), we "
    "constructed a percentage-scale residential environmental quality score from three household indicators\u2014"
    "cooking fuel, drinking water and building structure\u2014and, among 1,910 middle-aged and older adults who "
    "slept <6 h per night at baseline and scored below the depression screening threshold, identified depressive "
    "symptom trajectories with a linear latent-class growth model with free mixing proportions and examined the "
    "association between baseline environmental quality and trajectory membership. The model estimated four "
    "trajectories: moderate-decreasing (43.7%), very-low slowly decreasing (8.9%), high-rising (35.3%) and "
    "high-steep rising (12.1%) (999, 146, 596 and 169 participants assigned by modal posterior probability, "
    "respectively); with the moderate-decreasing class as reference, the high-steep rising class had a "
    "model-predicted increase in CES-D-10 from 6.26 to 17.09, and 92.3% (131/142) of the assigned participants "
    "observed in 2015 reached the 10-point threshold. Compared with the worst residential environmental quality "
    "stratum, the best stratum had an unadjusted odds ratio of 0.58 (95% CI 0.39\u20130.85, P=0.005) for "
    "membership in the high-steep rising class; the association was attenuated and non-significant after "
    "adjustment for demographic variables and health behaviours (OR 0.87, 95% CI 0.56\u20131.35, P=0.531; trend "
    "test P=0.531), and the adjusted OR per 10-point increase in the continuous score was 0.95 (95% CI "
    "0.89\u20131.02, P=0.166). Neither the interaction of the environmental score with sex nor that with sleep "
    "duration was detected (likelihood-ratio test P=0.941 and 0.719); across twelve sensitivity analyses "
    "(including three cut-off cohorts refitted with the free-proportion K=4 model), adjusted ORs ranged from "
    "0.46 to 1.11 and none was significant; item S9 could not be performed because sleep-aid use was not asked "
    "of the full cohort in 2011. These results indicate that the association between baseline residential "
    "environmental quality and the rapidly rising depressive symptom trajectory among short-sleeping "
    "middle-aged and older adults was in the protective direction when unadjusted, attenuated and became "
    "non-significant after adjustment, and was consistent in direction but non-significant in most sensitivity "
    "analyses; it is not yet sufficient to serve alone as a basis for tiered prevention screening, and its "
    "policy value needs to be reassessed after multi-wave exposure reconstruction and external validation."
)

EN[7] = (
    "Population ageing is accelerating worldwide, and living with disease and mental health problems are "
    "becoming increasingly prominent, driving up family caregiving burden and socioeconomic costs. China is "
    "ageing on a larger scale and at a faster pace: by the end of 2025, its population aged 60 years and older "
    "had reached 323 million. Depressive symptoms impose a heavy burden on middle-aged and older adults{S} and "
    "are associated with sleep disturbance, cognitive decline, suicide risk and elevated all-cause mortality, "
    "as well as with the progression of cardiovascular\u2013kidney\u2013metabolic syndrome{S}. Given the complex "
    "aetiology of depressive symptoms and the fact that their clinical manifestation often becomes apparent "
    "only late in the course, identifying modifiable upstream factors and interrupting the transition of "
    "symptoms from a risk state to a clinically significant level have become a public health priority."
)

EN[8] = (
    "Sleep is an attractive upstream target. Sleep characteristics are associated with multiple biological "
    "ageing clocks{S}; systematic reviews and prospective cohort studies show that middle-aged and older adults "
    "with sleep disturbance have a markedly elevated risk of incident depression{S}, and this association is "
    "difficult to explain by reverse causation{S}; sleep and affect are bidirectionally associated at the daily "
    "level{S}, and the comorbidity of insomnia and depressive symptoms is modified by psychosocial and cultural "
    "factors{S}. Mechanistic studies suggest that sleep disturbance can impair emotion regulation through "
    "sustained activation of the hypothalamic\u2013pituitary\u2013adrenal axis, elevated inflammation and reduced "
    "glymphatic clearance efficiency{S}. However, among short sleepers alike, there are marked differences in "
    "whether and how severely depressive symptoms subsequently emerge; the interactive effects of sleep "
    "duration with lifestyle and comorbidity on depressive symptoms{S} indicate that being at high risk implies "
    "only an elevated probability at the population level, and the heterogeneity of individual trajectories "
    "calls for further identification of external conditions that promote or buffer this risk transition. A "
    "single-time-point scale score reflects only the symptom level at the time of screening and cannot "
    "distinguish persistently low scorers from those who rise during follow-up. Therefore, characterising "
    "trajectories with repeated measures and then testing the association between exposure and trajectory "
    "membership is a key approach to identifying the 'rising subgroup that needs intervention'."
)

EN[9] = (
    "Residential environment is the contextual exposure to which middle-aged and older adults are exposed for "
    "the longest time and which can be improved through policy and household modification. Existing Chinese "
    "studies have found that the physical housing environment and living arrangements are associated with "
    "depressive symptoms in older adults{S}, but most are cross-sectional, single-exposure designs in the "
    "general population and cannot answer whether the environment is associated with depressive conversion "
    "trajectories in the high-risk short-sleeping population. Combining multidimensional indicators such as "
    "fuel, water and housing into a cumulative score has methodological precedent, but previous scores have "
    "mostly been used for somatic outcomes such as sarcopenia{S} and have not yet been transferred to "
    "psychological outcomes and the conversion process in high-risk populations. Theoretically, the life-course "
    "view of cumulative exposure, the exposome community's emphasis on 'what the individual actually lives "
    "through'{S}, and the concept of protective effect modification in environmental health resilience "
    "frameworks{S} all suggest that basic household living conditions can serve as a proxy anchor for "
    "long-term cumulative exposure and be tested within a high-risk window."
)

EN[10] = (
    "In summary, existing evidence has gaps in five respects: lack of prospective designs to establish "
    "temporality, lack of integrated measurement of multidimensional exposure, lack of targeting of high-risk "
    "populations, lack of analytic strategies with trajectories as the outcome, and lack of tests of effect "
    "heterogeneity such as sex and sleep-duration gradients. These gaps converge on one point: research that "
    "simultaneously incorporates a high-risk population, multidimensional environmental exposure, longitudinal "
    "trajectories and effect heterogeneity remains unaddressed."
)

EN[11] = (
    "In this study, we used three waves of CHARLS data from 2011 to 2015{S} to characterise depressive symptom "
    "trajectories in a cohort that slept short and had no significant depressive symptoms at baseline, and to "
    "examine the association between baseline residential environmental quality and trajectory membership. "
    "Among 1,910 middle-aged and older adults who slept short at baseline and had no significant depressive "
    "symptoms, a free-proportion latent-class growth model estimated four trajectories (model-estimated shares: "
    "moderate-decreasing 43.7%, very-low slowly decreasing 8.9%, high-rising 35.3% and high-steep rising "
    "12.1%); with the moderate-decreasing class as reference, 92.3% (131/142) of the assigned participants of "
    "the high-steep rising class who were observed in 2015 reached the 10-point threshold. Compared with the "
    "worst residential environmental quality stratum, the best stratum had an unadjusted OR of 0.58 (95% CI "
    "0.39\u20130.85) for membership in the high-steep rising class, 0.87 (0.56\u20131.35, P=0.531) after "
    "adjustment for demographic characteristics and health behaviours, and an adjusted OR per 10 points of the "
    "continuous score of 0.95 (0.89\u20131.02, P=0.166); interactions of the environment with sex and sleep "
    "duration were not detected (likelihood-ratio test P=0.941 and 0.719); across twelve sensitivity analyses "
    "(including three cut-off cohorts refitted with the free-proportion K=4 model), adjusted ORs ranged from "
    "0.46 to 1.11 and none was significant; item S9 could not be performed because sleep-aid use was not asked "
    "of the full cohort in 2011."
)

EN[13] = "Study population and baseline characteristics"

EN[18] = (
    "The source population comprised all 17,596 baseline respondents in 2011 (S0). Screening proceeded in the "
    "order S0\u2192S1\u2192S2\u2192S3: S0\u2192S1 excluded 1,525 participants whose sleep duration was missing or "
    "outside (0, 14] h, leaving 16,071; S1\u2192S2 excluded 893 participants whose depression scale was "
    "incomplete (all ten items required), leaving 15,178; and S2\u2192S3 excluded 13,268 participants who were "
    "not short sleepers or had a baseline CES-D-10 score \u226510, yielding the high-risk cohort of 1,910 "
    "(17,596\u22121,525=16,071; 16,071\u2212893=15,178; 15,178\u221213,268=1,910). Follow-up data were available "
    "for 1,460 participants in 2013 (76.4%) and 1,405 in 2015 (73.6%), with 1,193 (62.5%) assessed at both waves; "
    "this is a descriptive complete-case sample. The latent-class growth model included all 1,910 participants "
    "via FIML and did not require three complete waves; the residential environmental score and covariates were "
    "available for 1,855 participants (poor 487, middle 439, good 929), with n=1,855 in model 1, 1,853 in model "
    "2 and 1,852 in model 3; 1,841 also had the anxiety proxy (Fig. 1)."
)

EN[19] = (
    "Table 1 shows that the three baseline strata differed in age, education, smoking, alcohol use and "
    "urban/rural distribution: compared with the good stratum, the poor stratum was 1.6 years older "
    "(61.3\u00b110.0 vs 59.7\u00b19.8 years, one-way ANOVA P=0.011), had a 23.5-percentage-point higher "
    "proportion with primary school education or below (80.7% vs 57.2%, \u03c7\u00b2 test P<0.001) and a "
    "47.7-percentage-point lower proportion living in urban communities (14.8% vs 62.5%, P<0.001), and had higher "
    "proportions of current smoking (44.4% vs 38.0%, P=0.013) and alcohol use in the past year (29.6% vs 25.4%, "
    "P=0.011); sex (48.7% vs 51.5%, P=0.288), having a spouse (85.0% vs 87.2%, P=0.373) and number of chronic "
    "diseases (1.28\u00b11.29 vs 1.34\u00b11.33, P=0.565) did not differ significantly; baseline CES-D-10 score "
    "(5.39\u00b12.66 vs 5.18\u00b12.69, P=0.084) and sleep duration (4.2\u00b11.0 vs 4.4\u00b10.9 h, P<0.001) "
    "are also shown in Table 1."
)

EN[20] = "Cross-sectional associations of environmental quality with short sleep and depressive symptoms"

EN[23] = (
    "In the cross-sectional analysis, the detection rate of short sleep in the poor, middle and good strata was "
    "35.4% (1,509/4,265), 32.8% (1,217/3,708) and 26.4% (1,833/6,931), respectively. Per 10-point increase in "
    "the continuous score, the OR was 0.935 (95% CI 0.919\u20130.950, P<0.001, n=14,904) in model 1 "
    "(unadjusted), 0.963 (0.945\u20130.981, P<0.001, n=14,874) in model 2 (adding demographics) and 0.972 "
    "(0.954\u20130.990, P=0.002, n=14,872) in model 3 (further adding health behaviours). With the good stratum as "
    "reference, the categorical model 3 estimates were an OR for short sleep of 1.170 (1.031\u20131.327, P=0.015) "
    "for the poor stratum and 1.127 (1.010\u20131.258, P=0.033) for the middle stratum, indicating that the worse "
    "the environment, the more likely short sleep was; with the three strata coded as an ordinal variable from "
    "poor to middle to good, the OR per grade increase was 0.924 (0.868\u20130.984, P=0.014) (Fig. 2a)."
)

EN[24] = (
    "With depressive symptoms (CES-D-10\u226510) as the outcome, the detection rates in the three strata were "
    "47.9% (2,071/4,325), 42.6% (1,583/3,717) and 27.2% (1,856/6,814). The OR per 10-point increase changed from "
    "0.869 (0.854\u20130.884, P<0.001, n=14,856) in model 1 to 0.895 (0.877\u20130.913, P<0.001, n=14,819) in "
    "model 2 and 0.903 (0.885\u20130.921, P<0.001, n=14,817) in model 3; when short sleep was further added to model 3 "
    "(model 3b) it was 0.901 (0.883\u20130.920, P<0.001, n=14,094), with virtually no change in effect size "
    "(0.903 vs 0.901). With the good stratum as reference, the categorical model 3 results showed an OR for "
    "depressive symptoms of 1.871 (1.627\u20132.151, P<0.001) for the poor stratum and 1.646 "
    "(1.448\u20131.872, P<0.001) for the middle stratum; the ordinal trend OR from poor to middle to good was "
    "0.730 (0.681\u20130.782, P<0.001) (Fig. 2b)."
)

EN[25] = (
    "When the product term 'environmental score \u00d7 short sleep' was added to model 3 with depressive "
    "symptoms as the outcome, the product-term OR was 1.001 (95% CI 0.972\u20131.030, P=0.962), with "
    "likelihood-ratio test \u03c7\u00b2=0.003 (df=1), P=0.958, indicating no interaction. Stratified by "
    "short-sleep status, the OR per 10 points of the environmental score was 0.899 (0.874\u20130.925, P<0.001, "
    "n=4,284) among short sleepers and 0.902 (0.881\u20130.924, P<0.001, n=9,810) among non-short sleepers, almost "
    "identical. The direction and magnitude of the point estimates were retained, but the interaction did not "
    "reach statistical significance."
)

EN[26] = "Heterogeneous trajectories of depressive symptoms"

EN[31] = (
    "Fit indices of the 1\u20135 class free-proportion models are shown in Table 2. AIC and aBIC decreased "
    "continuously with the number of classes and were lowest at 5 classes (26,174.5 and 26,219.7), whereas BIC "
    "levelled off after 4 classes (26,329.5 at 3 classes, 26,285.8 at 4 classes and 26,280.1 at 5 classes, only "
    "5.7 lower at 5 classes); entropy was highest at 2 classes (0.587), 0.625 at 5 classes and 0.556 at 4 "
    "classes; AvePP decreased from 0.874 at 2 classes to 0.727 at 4 classes and 0.738 at 5 classes. Formal "
    "likelihood-ratio tests were performed in Mplus 8.3: for 2 versus 1 class and 3 versus 2 classes, the VLMR, "
    "adjusted LMR and BLRT all had P<0.001; for 4 versus 3 classes, the VLMR P=0.007, adjusted LMR P=0.008 and "
    "BLRT P<0.001 (979 of 1,000 bootstrap draws valid, 21 non-converged), supporting 4 classes over 3. For 5 "
    "versus 4 classes, the BLRT was nominally significant (P=0.008; 1,973 of 2,000 draws valid, 27 "
    "non-converged), but the VLMR and adjusted LMR were both non-significant (P=0.723 and 0.726), local-maximum "
    "warnings occurred in as many as 56.4% (1,113/1,973) of the bootstrap draws, and the smallest class "
    "accounted for only 3.7% (n=69), indicating an unstable model; the smallest class of the 4-class solution "
    "was 8.9% (n=146), and every class was of substantial size. Combining information criteria, the 4-versus-3-"
    "class likelihood-ratio tests, class size and stability, the main model was frozen at 4 classes; it should "
    "be noted that not all indices consistently supported 4 classes (BIC was lowest at 5 classes, and entropy "
    "was higher at 5 and 2 classes than at 4 classes), so the determination of 4 classes was the result of a "
    "joint judgement of stability and identifiability."
)

EN[32] = (
    "Parameters of the final 4-class model are shown in Table 2 and Fig. 3 (temporal loadings 0, 2 and 4 years; "
    "all slopes are changes per year): the moderate-decreasing class (class 1, model share 43.7%, 999 "
    "participants assigned) had an intercept of 5.41 (SE 0.15) and a slope of \u22120.309 per year (SE 0.059, "
    "P<0.001), with predicted means of 5.41, 4.80 and 4.18 in 2011, 2013 and 2015; the very-low slowly "
    "decreasing class (class 2, 8.9%, 146 participants) had an intercept of 2.40 (0.21) and a slope of "
    "\u22120.176 per year (SE 0.081, P=0.029), with predicted means of 2.40, 2.04 and 1.69; the high-rising "
    "class (class 3, 35.3%, 596 participants) had an intercept of 6.10 (0.12) and a slope of 0.895 per year "
    "(SE 0.128, P<0.001), with predicted means of 6.10, 7.89 and 9.68; and the high-steep rising class "
    "(class 4, 12.1%, 169 participants) had an intercept of 6.26 (0.20) and a slope of 2.709 per year "
    "(SE 0.397, P<0.001), with predicted means of 6.26, 11.67 and 17.09. The corresponding observed means were "
    "5.30/4.98/3.97, 2.16/1.87/1.25, 5.84/9.32/9.91 and 6.02/13.65/18.10, consistent with the predictions; "
    "class labels were determined from these final predicted means, observed means and threshold-crossing "
    "proportions, and do not carry over the class names of the earlier 3-class solution. In 2013, 46.6% "
    "(224/481) of the high-rising class and 72.1% (106/147) of the high-steep rising class reached the 10-point "
    "threshold, rising to 56.0% (270/482) and 92.3% (131/142), respectively, in 2015; the moderate-decreasing "
    "and very-low slowly decreasing classes were both 0% in 2015 (0/655 and 0/126). Regarding classification "
    "quality, the 4-class solution had an entropy of 0.556 and an overall average posterior probability of "
    "0.727, with class-specific average posterior probabilities of 0.71, 0.70, 0.74 and 0.82, and proportions "
    "with posterior probability \u22650.8 of 36.4%, 26.7%, 46.6% and 57.4%, respectively."
)

EN[33] = (
    "The conclusion was unchanged after correction for classification error. In the same analytic sample "
    "(n=1,852), the four classes based on modal posterior assignment accounted for 52.1%, 7.8%, 31.2% and 9.0%; "
    "after correction by multiple imputation from posterior probabilities (100 random draws, random seed "
    "20261223, combined using Rubin's rules), the proportions were 43.6%, 9.0%, 35.2% and 12.2%, close to the "
    "model-estimated class shares (43.7%/8.9%/35.3%/12.1%). This procedure is an approximate classification-error "
    "correction: it uses only posterior-probability multiple imputation, is not a formal implementation of BCH "
    "or ML3, and does not fully propagate classification uncertainty into the variance. After correction, the OR "
    "for the good versus poor stratum for membership in the high-steep rising class was 0.894 "
    "(0.560\u20131.427, P=0.639); the one-step joint model (covariates and free class intercepts entering the "
    "class-probability model, n=1,841) gave 0.915 (0.437\u20131.917, P=0.813), but with the anxiety proxy in the "
    "class-probability equation this model showed quasi-complete separation (the Hessian was 51/51 positive but "
    "its smallest eigenvalue was about 2.3\u00d710\u207b\u2078), so it is only an exploratory numerical estimate "
    "and its confidence interval is for diagnostic reference only (Table 3, Fig. 4b)."
)

EN[34] = "Association between environmental quality and trajectory membership"

EN[39] = (
    "The main contrasts from the multinomial logistic regression with the moderate-decreasing class as the "
    "reference outcome and the poor stratum as the reference exposure are shown in Table 3 and Fig. 4. In the "
    "unadjusted model (model 1, n=1,855), the OR for the good stratum for membership in the high-steep rising "
    "class was 0.578 (95% CI 0.394\u20130.848, P=0.005) and that for the middle stratum was 0.755 "
    "(0.482\u20131.182, P=0.219); in model 2 (n=1,853) they were 0.845 (0.546\u20131.309, P=0.451) and 0.877 "
    "(0.554\u20131.390, P=0.578); in model 3 (n=1,852) they were 0.868 (0.558\u20131.351, P=0.531) and 0.878 "
    "(0.551\u20131.398, P=0.583); with the anxiety proxy additionally included (n=1,841), the estimate was 0.881 "
    "(0.563\u20131.378, P=0.579). Contrasts of the other classes versus the reference class were all "
    "non-significant: in model 3, the OR for the good stratum for membership in the high-rising class was 1.048 "
    "(0.794\u20131.383, P=0.740) and that for the middle stratum was 1.073 (0.792\u20131.453, P=0.651); the "
    "corresponding ORs for membership in the very-low slowly decreasing class were 1.189 (0.720\u20131.963, "
    "P=0.499) and 1.222 (0.711\u20132.101, P=0.468) (full contrasts in Source Data). The crude association "
    "therefore mainly reflected the older age and lower education of the poor stratum and was markedly "
    "attenuated and non-significant after adjustment."
)

EN[40] = (
    "With the environmental score as a continuous variable, the OR per 10-point increase for membership in the "
    "high-steep rising class was 0.900 (0.853\u20130.951, P<0.001) in model 1, 0.952 (0.891\u20131.017, "
    "P=0.143) in model 2 and 0.954 (0.893\u20131.020, P=0.166) in model 3; the corresponding trend tests treating "
    "the three strata as an ordinal variable gave ORs of 0.759 (0.626\u20130.920, P=0.005) in model 1, 0.919 "
    "(0.737\u20131.146, P=0.452) in model 2 and 0.931 (0.745\u20131.164, P=0.531) in model 3. In the crude model, "
    "both the per-10-point and per-grade trends were significant; after adjustment for demographics and health "
    "behaviours, the effect sizes contracted towards the null and were non-significant."
)

EN[41] = (
    "After correction for classification error by multiple imputation from posterior probabilities, the OR for "
    "good versus poor was 0.894 (0.560\u20131.427, P=0.639), with the point estimate moving towards the null and "
    "the confidence interval widening; the one-step joint model gave 0.915 (0.437\u20131.917, P=0.813), but its "
    "covariance was near-singular (smallest Hessian eigenvalue about 2.3\u00d710\u207b\u2078), so it is an "
    "exploratory numerical estimate whose interval is for diagnostic reference only. Both corrections agreed in "
    "direction with the main analysis (0.868, 0.558\u20131.351, P=0.531) and were non-significant, indicating "
    "that the 'non-significant' conclusion after adjustment was not caused by classification error; at the same "
    "time, they caution that the categorical point estimates are unstable and can only serve as directional "
    "evidence, not sufficient to support precise interpretation of effect sizes."
)

EN[42] = (
    "Mean CES-D-10 scores in 2011\u20132015 by baseline environmental stratum were as follows: the poor stratum "
    "rose from 5.39 to 7.58 and then to 7.78 (370 observed in 2013 and 357 in 2015), the middle stratum from "
    "5.50 to 6.92 and then to 7.25 (358 and 356), and the good stratum from 5.18 to 6.70 and then to 6.85 "
    "(697 and 655); in 2015, the proportions reaching 10 points were 34.5%, 27.2% and 26.3%, respectively. These "
    "results are descriptive only and no statistical inference is drawn; because the baseline time point was "
    "used both for exposure assessment and as the trajectory origin, these means cannot be used to infer "
    "temporal order or cumulative effects."
)

EN[43] = "Interactions and sensitivity analyses"

EN[46] = (
    "Exploratory interaction tests showed that the product term 'environmental score \u00d7 sex' had an OR of "
    "1.011 (0.900\u20131.136, P=0.855), with likelihood-ratio test \u03c7\u00b2=0.397 (df=3), P=0.941, "
    "indicating no interaction. In sex-stratified analyses (per 10 points, model 3 covariates, n=1,852), the OR "
    "was 0.938 (0.842\u20131.044, P=0.242, n=931) in men and 0.969 (0.888\u20131.057, P=0.481, n=921) in women; "
    "neither was significant, and no pattern of one subgroup being significant while the other was not was "
    "observed (Fig. 5a)."
)

EN[47] = (
    "All participants in this cohort were short sleepers, so only the duration gradient within short sleepers "
    "could be examined. Using centred sleep duration (mean 4.31 h, s.d. 0.93) to form a product term with the "
    "environmental score, the product-term OR was 0.976 (95% CI 0.922\u20131.033, P=0.398), with "
    "likelihood-ratio test \u03c7\u00b2=1.344 (df=3), P=0.719. The point estimate suggests that each additional "
    "1 h of sleep multiplies the OR per 10 points of the environmental score by a further 0.98, but this did "
    "not reach statistical significance, and sleep duration cannot be asserted on this basis to have a "
    "buffering effect (Fig. 5a)."
)

EN[48] = (
    "Sensitivity analyses are shown in Fig. 5b. All pre-specified sensitivity analyses were redone around the "
    "K=4 free-proportion model. S1 changed the cut-off to CES-D-10\u226512 and re-screened the cohort (n=2,379; "
    "environmental score available in 2,314 and 2,308 included in the model), refitted the 4-class trajectories "
    "from 30 starting values (all 30 reached the same best log-likelihood; smallest class share 8.9%), and "
    "yielded an OR of 0.686 (0.417\u20131.130, P=0.139) for the good versus poor stratum for membership in the "
    "high-steep rising class. S2 used the 9-item definition: \u226510 (n=2,378, model 2,309, 30/30 starting "
    "values converged, smallest class 11.0%) gave OR 0.705 (0.469\u20131.060, P=0.093); \u22659 (n=2,120, model "
    "2,057, 28/30 starting values reached the best log-likelihood, smallest class 9.3%) gave OR 0.696 "
    "(0.458\u20131.057, P=0.089); the 9-item \u22659 cohort was a complete subset of the 9-item \u226510 cohort "
    "(2,120/2,120), so the two cannot be regarded as mutually independent replicate evidence. S4 additionally "
    "included PM2.5 (OR 0.868, 0.558\u20131.351, P=0.531, n=1,852) and indoor temperature (0.886, "
    "0.569\u20131.380, P=0.593, n=1,849). S5 further adjusted for the baseline CES-D-10 continuous score (0.869, "
    "0.557\u20131.357, P=0.537, n=1,852). S6 stratified by urban/rural residence and sex: rural 1.112 "
    "(0.681\u20131.813, P=0.672, n=1,057), urban 0.460 (0.182\u20131.164, P=0.101, n=795), men 0.894 "
    "(0.458\u20131.744, P=0.742, n=931) and women 0.881 (0.484\u20131.603, P=0.678, n=921). S7 multiple "
    "imputation of covariates (20 imputations, combined using Rubin's rules) gave 0.867 (0.557\u20131.350, "
    "P=0.528, n=1,855). S8 inverse-probability weighting (62.9% response at both waves, mean weight 1.66) gave "
    "0.881 (0.567\u20131.368, P=0.572, n=1,852). Item S3, the post hoc continuous-outcome analysis: \u03b2 per "
    "10 points of the 2015 CES-D-10 continuous score was \u22120.192 (SE 0.055, \u22120.299 to \u22120.085, "
    "P<0.001, n=1,368) in model 1 and \u22120.086 (SE 0.061, \u22120.205 to 0.033, P=0.156, n=1,366) in model "
    "3; this analysis is a single-time-point regression in 2015 only, does not characterise trajectories, and is "
    "not combined with the OR-type results. In addition, a continuous score reweighted by principal component "
    "analysis (loadings of the three indicators 0.62/0.56/0.55, first principal component explaining 49.4% of "
    "the variance) gave an OR per 10 points of 0.945 (0.880\u20131.016, P=0.124, n=1,852), a scoring sensitivity "
    "control reported separately. Overall, among the twelve OR-type sensitivity analyses, eleven point estimates "
    "were below 1 (only the rural stratum was 1.11), adjusted ORs ranged from 0.46 to 1.11, and the direction "
    "was broadly consistent with the main analysis, but none reached statistical significance (P=0.089\u20130.742); "
    "item S3 was replaced by the post hoc continuous-outcome analysis and item S9 could not be performed. "
    "Robustness is therefore limited to the level of direction: the effect size is unstable across cut-offs, "
    "subgroups and scoring methods, and sampling fluctuation due to the limited sample size of stratified "
    "analyses cannot be excluded."
)

EN[50] = (
    "In this cohort of middle-aged and older adults who slept short and had no significant depressive symptoms "
    "at baseline, we characterised depressive symptom trajectories with three waves of repeated measures and "
    "tested the association between baseline residential environmental quality and trajectory membership. The "
    "four-class free-proportion latent-class growth model estimated four trajectories among 1,910 participants "
    "(model-estimated shares): the moderate-decreasing class accounted for 43.7% (999 participants assigned by "
    "modal posterior probability, 52.3%), with predicted CES-D-10 decreasing gradually from 5.41 to 4.18; the "
    "very-low slowly decreasing class for 8.9% (146 participants, 7.6%), with predicted scores decreasing from "
    "2.40 to 1.69, both predictions remaining below the threshold; the high-rising class for 35.3% (596 "
    "participants, 31.2%), with predicted scores rising from 6.10 to 9.68, and 56.0% (270/482) of the observed "
    "assigned participants in 2015 having already reached the 10-point threshold; and the high-steep rising "
    "class for 12.1% (169 participants, 8.8%), with model-predicted CES-D-10 rising from 6.26 to 17.09, and "
    "72.1% (106/147) in 2013 and 92.3% (131/142) in 2015 of the observed assigned participants reaching the "
    "10-point threshold. Compared with the worst stratum, the best baseline residential environmental quality "
    "stratum had an unadjusted OR of 0.58 (95% CI 0.39\u20130.85) for membership in the high-steep rising class, "
    "which attenuated to 0.87 (0.56\u20131.35, P=0.531) after adjustment for demographics and health behaviours, "
    "and the adjusted OR per 10-point increase in the continuous score was 0.95 (0.89\u20131.02, P=0.166); "
    "contrasts of the other classes versus the reference class were all non-significant (adjusted OR 1.05, 95% "
    "CI 0.79\u20131.38 for the high-rising class; 1.19, 0.72\u20131.96 for the very-low slowly decreasing class). "
    "Compared with the cross-sectional result in the same data (OR 0.90 per 10 points of the environmental score "
    "for depressive symptoms), the longitudinal association was directionally consistent in the crude model but "
    "non-significant after adjustment, suggesting that the cross-sectional estimate may be inflated by "
    "contemporaneous measurement of exposure and outcome and may also incorporate residual confounding by "
    "socioeconomic position and urban\u2013rural differences; this does not negate an association between "
    "residential environment and emotional health, but suggests that, with trajectories as the outcome and after "
    "adjustment for education and urban/rural residence, its independent contribution is limited."
)

EN[51] = (
    "If an association between environmental disadvantage and rising trajectories were supported, its "
    "interpretation would require caution. This study used an equally weighted score of three household "
    "indicators\u2014fuel, drinking water and building structure\u2014as a proxy anchor for long-term cumulative "
    "exposure, closer to the 'specific external exposome' of the exposome community consensus{S}, that is, the "
    "living conditions actually experienced by individuals, rather than regional average pollution "
    "concentrations{S}. Existing mechanistic studies suggest that adverse living conditions may erode "
    "emotion-regulation reserve through oxidative stress, chronic inflammation, hypothalamic\u2013pituitary\u2013"
    "adrenal axis activation, aggravation of somatic comorbidity and restricted outdoor activity; sleep "
    "problems may simultaneously act in this chain as a target of environmental effects and as a prodromal "
    "signal of depressive conversion. However, this study did not measure inflammatory, hormonal or "
    "neuroimaging markers, nor did it include protective dimensions such as green-space accessibility and "
    "social connectedness, so the above pathways cannot be tested mechanistically. Interaction tests detected "
    "no interaction of the environmental score with sex (likelihood-ratio test P=0.941) or with sleep duration "
    "(P=0.719), suggesting that in this sample environmental disadvantage did not specifically amplify the risk "
    "of women or of shorter sleepers; however, the power of interaction tests was limited by sample size (1,852 "
    "participants, about 167 cases in the high-steep rising class), so negative results can only be judged as "
    "'not detected here' and are not sufficient to conclude that no heterogeneity exists; in sex-stratified "
    "analyses neither men (OR 0.94, 95% CI 0.84\u20131.04) nor women (0.97, 0.89\u20131.06) showed a significant "
    "association for the continuous score, and no pattern of one subgroup being significant while the other was "
    "not was observed."
)

EN[52] = (
    "At the practical level, cleaner cooking fuel, safe drinking water programmes and improved housing "
    "structural stability are all actionable public policy targets{S}. Given that the adjusted association was "
    "non-significant and the effect size was unstable across sensitivity analyses, current evidence does not yet "
    "support residential environment as an independent screening indicator; only when multi-wave exposure "
    "reconstruction and external validation support an independent effect could a 'sleep\u2013environment\u2013"
    "emotion' joint screening pathway for short-sleeping high-risk populations consider prioritising limited "
    "resources for those with overlapping environmental disadvantage and sleep risk. It should be emphasised "
    "that this study is an observational association, and the baseline environmental score was measured "
    "contemporaneously with the trajectory that includes baseline, so it does not constitute temporal evidence "
    "that 'exposure precedes outcome'; the conclusion should be phrased as 'associated with rising depressive "
    "symptom trajectories', not as 'causing clinical depression onset'."
)

EN[53] = (
    "This study has several limitations. First, the environmental score was measured only once at baseline; "
    "moves, fuel switching or housing structure changes could not be recorded, so exposure dynamics and "
    "sensitive windows cannot be characterised. Second, the three indicators were combined with equal weights; "
    "although the algorithm is open and can be verified step by step, it cannot reflect the relative weights of "
    "dimensions or interactions among them, nor does it cover living comfort and subjective environmental "
    "experience. Third, short sleep was defined by a single self-reported duration item{S}; adequate duration "
    "does not equal good sleep quality, and the sleep item in the depression screening scale overlaps "
    "semantically with the exposure, so residual criterion contamination cannot be completely excluded; a "
    "nine-item version excluding that item was used as a sensitivity control. Fourth, excluding depression at "
    "baseline and controlling for the baseline continuous score can only block the backward path at the "
    "baseline time point; measurement every 2\u20134 years cannot capture the daily bidirectional cycle between "
    "sleep and affect{S}. Fifth, the statistical power of interaction tests was limited by sample size (1,852 "
    "participants, about 167 cases in the high-steep rising class), so negative results can only be judged as "
    "not detected here. Sixth, the cohort retained only those measurable at follow-up; covariate multiple "
    "imputation and inverse-probability weighting were used as sensitivity controls (consistent in direction). "
    "Seventh, childhood adversity and life-course stress exposure have no corresponding measurements in the "
    "data{S} and could not be included in the model. Eighth, the classification separation of the four "
    "trajectories was limited (entropy 0.556, average posterior probability 0.727, class-specific average "
    "posterior probabilities 0.70\u20130.82, smallest class 8.9%), and modal assignment itself carries "
    "uncertainty; although a one-step joint model and posterior-probability sampling imputation (100 draws) were "
    "used as approximate corrections, class membership should still be regarded as an approximate "
    "characterisation, and the class structure needs validation in independent samples. In addition, the "
    "smallest class of the five-class solution was only 3.7% (n=69) and local-maximum warnings were frequent in "
    "bootstrap draws; although the choice of four classes was supported by the formal likelihood-ratio tests of "
    "K=4 versus K=3, not all fit indices were uniformly optimal (BIC was lowest at 5 classes and entropy "
    "highest at 5 classes), and the final determination of the number of classes rests on a joint judgement of "
    "stability and identifiability."
)

EN[54] = (
    "Future research could incorporate environmental information from later CHARLS waves to reconstruct "
    "exposure trajectories, test temporality and causation with cross-lagged or natural-experiment designs, and "
    "apply appropriate causal-inference methods when exposures or outcomes are missing{S}, while using methods "
    "such as principal component analysis and Bayesian kernel machine regression to handle dimension weights "
    "and mixed exposures. Combined with wearables and multi-omics indicators, this could advance the "
    "'environment\u2013sleep\u2013emotion' association to the mechanistic level."
)

EN[55] = (
    "This study differs from the team's other manuscripts under review in data source, study population and "
    "research question: this manuscript uses the CHARLS 2011\u20132015 cohort of middle-aged and older adults and "
    "examines the association between residential environmental quality and depressive symptom conversion among "
    "short sleepers; the other three manuscripts under review all use university student samples and address, "
    "respectively, the population characteristics of sleep and psychological crisis, intervention pathways, and "
    "technical approaches. The four do not overlap in sampling frame or in the operational definitions of "
    "exposure and outcome, and do not constitute duplicate publication. In accordance with the Nature "
    "Communications dual-publication policy, the related manuscripts under review have been disclosed in the "
    "cover letter with copies at submission."
)

EN[57] = "Study design and data source"

EN[58] = (
    "This study used a combined cross-sectional and prospective cohort design. Data came from the China Health "
    "and Retirement Longitudinal Study (CHARLS) 2011 national baseline and its 2013 and 2015 follow-up "
    "waves{S}. CHARLS covers 150 county-level units in 28 provinces (autonomous regions and municipalities) and "
    "uses a multistage stratified probability sampling design proportional to population size; the baseline had "
    "17,596 respondents, who were middle-aged and older adults aged 45 years and above. The CHARLS project was "
    "approved by the Peking University Institutional Review Board, and all respondents signed informed consent; "
    "this study used publicly available de-identified data, added no human-subject intervention and did not "
    "access identifiable personal information, and ethics review exemption or filing was handled according to "
    "the requirements of the authors' university and school."
)

EN[59] = "Study population and cohort screening"

EN[60] = (
    "The source population comprised all 17,596 baseline respondents in 2011 (S0). The high-risk cohort was "
    "defined as: mean sleep duration per night at baseline (2011) within (0, 14] h and <6 h (short sleep), "
    "together with a complete 10-item CES-D-10 and a total score <10 (below the depression screening "
    "threshold). Participants with missing sleep duration or duration outside (0, 14] h, or with an incomplete "
    "CES-D-10, could not be classified and were excluded layer by layer in the following order: S0\u2192S1 "
    "excluded 1,525 participants whose sleep duration was missing or outside (0, 14] h, leaving 16,071; S1\u2192S2 "
    "excluded 893 participants with an incomplete CES-D-10 (all ten items required), leaving 15,178; S2\u2192S3 excluded 13,268 "
    "participants who were not short sleepers or had baseline CES-D-10\u226510, yielding the high-risk cohort S3 "
    "of 1,910. All three steps were subtracted from the survivors of the preceding layer: "
    "17,596\u22121,525=16,071, 16,071\u2212893=15,178, 15,178\u221213,268=1,910. Follow-up assessment: 1,460 in "
    "2013 (S4) and 1,405 in 2015 (S5), with 1,193 (S6, 62.5%) assessed at both waves. The 1,193 in S6 are only "
    "a descriptive complete-case sample with three complete waves, not an inclusion criterion for the "
    "latent-class growth model; the model used all 1,910 participants with at least one wave of outcome via "
    "full-information maximum likelihood (FIML) and did not require three complete waves. The sample for the "
    "environmental score and its covariate models was determined by the completeness of the variables in each "
    "model: the residential environmental score was available for 1,855 participants (poor 487, middle 439, "
    "good 929); the trajectory multinomial logistic model had 1,855 participants in model 1, 1,853 in model 2, "
    "and 1,852 and 1,841 in model 3 and the model additionally including the anxiety proxy."
)

EN[61] = "Variable measurement"

EN[62] = (
    "Residential environmental quality score. Three indicators were combined with equal weights: main cooking "
    "fuel (solid fuel=0, gas or electricity=1), tap water (no=0, yes=1) and building structure (scored 0, 0.25, "
    "0.50, 0.75 or 1 according to structural stability; the 2015 seven-category coding was bridged to the "
    "2011/2013 coding by stability), calculated as:"
)

EN[63] = "env_score = 100 \u00d7 mean(fuel, tap water, building structure)"

EN[64] = (
    "All three indicators had to be available for scoring; the score ranges from 0 to 100, with higher values "
    "indicating a better environment, and was categorised as poor if \u226433.33, middle if 33.34\u201366.66 and "
    "good if \u226566.67 (scores are in steps of 1/12, with 33.33 assigned to poor and 66.67 to good). In 2011, "
    "a household-level score could be calculated for 9,835/10,081 (97.6%); in the high-risk cohort the three "
    "strata numbered 487/439/929. Toilet type was not included because type was not effectively recorded and "
    "missingness was 17%\u201382%; winter heating was not included because it shares the same origin as the "
    "treatment variable in the study design and was missing in 88.20% of respondents in 2015; perceived indoor "
    "temperature was not included because its cross-wave correlation was only 0.03. PM2.5 is external gridded "
    "data matched by city, differs in nature, and is listed separately as a sensitivity indicator. A score "
    "reweighted by principal component analysis served as a sensitivity control."
)

EN[65] = (
    "Short sleep. Defined by the item on mean sleep duration per night (da049), with a valid range of "
    "(0, 14] h and <6 h coded as short sleep{S}. Subjective sleep-difficulty self-report was not used, in order "
    "to reduce same-source bias caused by a shared 'subjective sleep experience' method factor with the sleep "
    "items of the depression scale. Short sleep is an operational behavioural indicator and does not constitute "
    "a clinical diagnosis of insomnia disorder."
)

EN[66] = (
    "Depressive symptoms. The Chinese version of the 10-item Center for Epidemiologic Studies Depression Scale "
    "(10 items scored 0\u20133 each, two items reverse-scored, total score 0\u201330){S} was used, with a score "
    "\u226510 defined as clinically significant depressive symptoms{S}; Cronbach's \u03b1=0.81. The main analysis "
    "used this standard definition; pre-specified sensitivity definitions included the 9-item version "
    "excluding the sleep item (0\u201327, with cut-offs of \u226510 and \u22659), the 10-item version at "
    "\u226512, and the continuous score. Changes in the cut-off alter the inclusion criteria, so the cohort must "
    "be re-screened, sample sizes recalculated and models re-run."
)

EN[67] = (
    "Covariates. Age (continuous), sex, education, marital status, urban/rural residence, number of chronic "
    "diseases (count of 14 self-reported conditions), current smoking and alcohol use in the past year; anxiety "
    "symptom score was included when the data were available. Longitudinal models further controlled for the "
    "baseline continuous depression score."
)

EN[68] = "Statistical analysis"

EN[69] = (
    "Both the cross-sectional and trajectory analyses used Python 3.8 (NumPy 1.24.4, pandas 2.0.3, SciPy "
    "1.10.1, statsmodels 0.14.1); the latent-class growth model was fitted with a self-written EM algorithm "
    "(linear, three time points, within-class residual variance fixed, FIML), with standard errors estimated "
    "cluster-robustly by household. Descriptive statistics compared the three environmental strata, using "
    "one-way ANOVA or the Kruskal\u2013Wallis test for continuous variables and \u03c7\u00b2 tests for "
    "categorical variables. In the cross-sectional part, nested logistic regressions were fitted with short "
    "sleep and depressive symptoms as outcomes, respectively: model 1 included only the environmental score; "
    "model 2 added age, sex, education, marital status and residence; model 3 further added current smoking, "
    "alcohol use in the past year and number of chronic diseases. When short sleep was the outcome, model 3 did "
    "not include short sleep itself; when depressive symptoms were the outcome, model 3 comprised demographic "
    "and health-behaviour covariates (without short sleep), and model 3b further added short sleep on top of model 3; the two "
    "were labelled separately in tables and figures. The environmental score entered the models both as a "
    "continuous variable (per 10 points) and as categories; categorical models used the good stratum as "
    "reference and reported ORs for the poor and middle strata relative to good; the three strata were also "
    "coded as an ordinal variable from poor to middle to good (0, 1, 2) for trend tests. A product term "
    "'environmental score \u00d7 short sleep' was included in the depressive-symptom model as an exploratory "
    "interaction test."
)

EN[70] = (
    "In the longitudinal part, a free-proportion linear latent-class growth model was fitted to CES-D-10 scores "
    "at the 2011, 2013 and 2015 waves (t=0, 2, 4): within-class intercepts and slopes were fixed (LCGA), "
    "within-class residual variances were equal across time points and allowed to differ across classes "
    "(within-class, time-invariant residual variances that were allowed to differ across classes), between-class "
    "residual covariances were 0, mixing proportions were freely estimated (one intercept per class), and "
    "missing data were handled by full-information maximum likelihood (FIML); models with 1\u20135 classes were "
    "fitted in sequence. Formal model selection was performed in Mplus 8.3 (TYPE=MIXTURE; ESTIMATOR=MLR; "
    "STARTS=1,000 200, 500 100 for K=1; TECH11 and TECH14 provided the VLMR, adjusted LMR and BLRT; "
    "LRTSTARTS=0 0 100 20, 0 0 40 8 for K=2; BLRT bootstrap draws 1,000 for K=2\u20134 and 2,000 for K=5); "
    "results were cross-checked with an independently written Python free-proportion EM algorithm (multiple "
    "starting values for each K; parameters, log-likelihood and modal posterior assignment agreed, "
    "|\u0394LL|\u22640.0004). The number of classes was determined jointly from information criteria, the "
    "VLMR/adjusted LMR/BLRT, entropy, AvePP, the proportion of the smallest class and interpretability of class "
    "shapes, without requiring all indices to be uniformly optimal. The 4-class solution was adopted and frozen "
    "as the main model: the reference class was the moderate-decreasing class (class 1, the largest share) and "
    "the main contrast was the high-steep rising class (class 4) versus the reference class; contrasts of the "
    "remaining classes versus the reference class are fully retained in the Source Data. Class membership was "
    "assigned by modal posterior probability, and class-specific entropy, AvePP, the proportion with posterior "
    "probability \u22650.8 and threshold-crossing proportions in 2013 and 2015 were reported. Classification "
    "error was handled in two further ways reported alongside the main analysis: first, a one-step joint model "
    "(covariates and free class intercepts entering the class-probability model directly, fitted with the "
    "validated Python implementation). When the anxiety proxy was included, the anxiety item in the "
    "class-probability equation formed quasi-complete separation between the very-low class and the reference "
    "class (Hessian 51/51 positive but smallest eigenvalue only about 2.3\u00d710\u207b\u2078; the trend and "
    "continuous-score specifications each had one non-positive eigenvalue), and the one-step joint fit in Mplus "
    "8.3 also did not converge to a stable non-degenerate solution (random starts produced an empty class or a "
    "boundary class containing only 3 participants), so the one-step results are only exploratory numerical "
    "estimates, whose standard errors and confidence intervals are for diagnostic reference and not for "
    "inference; second, an approximate classification-error correction by 100 random draws from the posterior "
    "probabilities (random seed 20261223, combined using Rubin's rules)\u2014this method relies only on "
    "posterior-probability imputation, is not a formal implementation of BCH or ML3, and does not additionally "
    "propagate classification uncertainty. Multinomial logistic regression was fitted with class as the "
    "outcome and environmental stratum as the main exposure (reference outcome class 1, reference exposure the "
    "poor stratum), reporting both the continuous score (per 10 points) and the ordinal trend "
    "(poor\u2192middle\u2192good 0/1/2), with standard errors cluster-robust by householdID. Exploratory "
    "interaction tests included two product terms, 'sex \u00d7 environmental score' and 'environmental score "
    "\u00d7 sleep duration' (likelihood-ratio test df=3); because the entire cohort consisted of short sleepers, "
    "the latter examined only the duration gradient within short sleepers."
)

EN[71] = (
    "Sensitivity analyses. All pre-specified sensitivity analyses were redone around the K=4 main model: S1 "
    "changed the cut-off to CES-D-10\u226512 and re-screened the cohort, refitting trajectories with the "
    "free-proportion K=4 model using multiple starting values; S2 the two definitions of the 9-item CES-D "
    "(0\u201327), \u226510 and \u22659 (two sensitivity estimates under the same pre-specified item set, likewise "
    "re-screened and refitted); S4 separately included PM2.5 and indoor temperature; S5 further adjusted for "
    "the baseline CES-D-10 continuous score; S6 stratified by urban/rural residence and sex; S7 multiple "
    "imputation of covariates (20 imputations, combined using Rubin's rules); S8 corrected for loss to "
    "follow-up by inverse-probability weighting. S1\u2013S3 used 30 random starting values each to fit the "
    "4-class trajectories (random seeds 20261241\u201320261243), recording convergence, the number of starting "
    "values reaching the best log-likelihood and the smallest class share; S4\u2013S8 retained the posterior "
    "assignment of the K=4 main model. Item S3 was originally planned as a continuous-score trajectory model "
    "and was not completed; instead, a linear regression with the 2015 CES-D-10 continuous score as the outcome "
    "was substituted as a post hoc supplementary analysis, labelled in the results and Fig. 5b as not "
    "pre-specified and not one of the nine analyses; item S9, excluding baseline sleep-aid users, could not be "
    "performed because the 2011 questionnaire did not ask this question of the full cohort (only 87 people were "
    "asked and none reported use). In addition, a score reweighted by principal component analysis served as a "
    "scoring sensitivity control, and estimates from the approximate classification-error correction were also "
    "reported. Whenever inclusion or scoring definitions changed, sample sizes were reported separately and not "
    "mixed with the main definition. All statistical tests were two-sided and P values are reported exactly; "
    "effect sizes are reported uniformly with 95% confidence intervals."
)

EN[72] = "Ethics and reporting"

EN[73] = (
    "This study used publicly available de-identified CHARLS data and added no human-subject intervention; "
    "ethics exemption or filing procedures will be completed before manuscript submission and noted in the "
    "article. The observational study was checked item by item against the STROBE checklist, the Reporting "
    "Summary required by Nature Communications was completed, and the behavioural and social sciences research "
    "design module was completed. The study was not preregistered; item S3 of the pre-specified sensitivity "
    "analyses could not be completed with the planned continuous-score trajectory model and was replaced by a "
    "post hoc continuous-outcome regression; item S9 could not be performed because the 2011 questionnaire did "
    "not ask the full cohort; both are explained in the Methods, Results and Fig. 5b, and all other sensitivity "
    "analyses were redone with the K=4 free-proportion model and reported in the main text."
)

EN[75] = (
    "CHARLS data are publicly available on application through the China Health and Retirement Longitudinal "
    "Study project at Peking University (https://charls.pku.edu.cn) after registration and signing a data-use "
    "agreement; this study used the 2011, 2013 and 2015 waves. Because the data-use agreement does not permit "
    "redistribution of individual-level records, individual-level analysis files generated in this study are "
    "not placed in a public repository; they can be fully reconstructed from the original CHARLS files using "
    "the cohort and environmental-score construction scripts and 01_build_master.py in the accompanying code "
    "repository (https://github.com/chenlinwnu/charls-housing-depression-trajectories; see Code Availability). "
    "Aggregated data supporting all figures and tables are provided with the paper as Source Data files, "
    "including Table 1\u20133 Source Data and Figure 1\u20135 Source Data (worksheets by figure panel, containing "
    "outcome, comparison direction, model, sample size, estimate, 95% CI and P value), and the aggregated "
    "results are also available in the repository (results_*.json, numbers.json)."
)

EN[77] = (
    "The data-cleaning, environmental-score construction and model-fitting code used in this study was written "
    "in Python 3.8 and is deposited in a public repository at "
    "https://github.com/chenlinwnu/charls-housing-depression-trajectories (MIT licence, see LICENSE); the code "
    "version corresponding to the revised manuscript is tagged v1.2.1. The analysis environment was Python "
    "3.8.8 (NumPy 1.24.4, pandas 2.0.3, SciPy 1.10.1, statsmodels 0.14.1, matplotlib 3.7.5); the free-proportion "
    "linear LCGA was implemented with a self-written EM algorithm, while model selection and the LMR-LRT/BLRT "
    "were performed in Mplus 8.3 (TYPE=MIXTURE, ESTIMATOR=MLR, TECH11/TECH14) and cross-checked with the Python "
    "implementation (|\u0394LL|\u22640.0004, identical modal posterior assignment). This version reproduces "
    "cohort and environmental-score construction, cross-sectional logistic regressions, K=1\u20135 LCGA fitting "
    "and model selection, the K=4 main model posterior probabilities, multinomial logistic regression, the "
    "one-step joint model and approximate classification-error correction, interaction tests, all sensitivity "
    "analyses, and all figures, tables and Source Data. The repository will be archived on Zenodo to obtain a "
    "DOI upon acceptance."
)

# Document properties (English version only)
CORE = {
    "title": EN[0],
    "author": "Han Zuojun; Chen Li",
    "subject": "Residential environmental quality and depressive symptom trajectories (CHARLS 2011-2015)",
    "comments": "English translation of the 1226 K=4 revised Chinese manuscript (code v1.2.1)",
}
