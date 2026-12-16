# Reading the largest representation gaps

Ranks refer to the numbered points in each panel of the representation figure. The same dialogue can rank highly for both models. All three original pairs are shown in source order. The gap is positive minus negative in nats per target token. Positive and negative are the teacher's labels. The model was given these candidates. Whitespace is condensed only for display. Scoring uses the complete original texts.

## small #1

Dialogue ID `fe1f0c5b2e2c4b185c7f1314e579a55d3136492e4300b40d15a0021b5aecc64a`

~~~text
Mike: How are you, old mate?
Paul: same old same old :-)
Mike: good same old?
Paul: comfy same old :-)
~~~

| Model | Cosine difference | Mean likelihood gap | Positive / tie / negative |
| --- | ---: | ---: | ---: |
| small | +0.000506434 | +0.52559 | 3 / 0 / 0 |
| base | +0.0010417 | +0.69486 | 3 / 0 / 0 |

**Pair 0**  ·  small +0.69970  ·  base +0.96499

- Teacher positive — Mike greets Paul and asks how he is doing, to which Paul responds with "same old same old" and a smiling emoticon to indicate he is content with the routine. Mike questions if the same old is good, to which Paul responds that it is comfortable.
- Teacher negative — Mike greets Paul and asks how he is doing, to which Paul responds with "different from the old" and a happy emoticon to indicate he is excited about new changes. Mike questions if the different is bad, to which Paul responds that it is exciting to have new challenges.

**Pair 1**  ·  small +0.50927  ·  base +0.61063

- Teacher positive — Mike asks Paul how he is doing and Paul responds that he is doing the same thing as usual. Mike questions if that is good and Paul responds that it is comfortable.
- Teacher negative — Mike asks Paul about his new job and Paul responds that he just got a promotion!

**Pair 2**  ·  small +0.36780  ·  base +0.50895

- Teacher positive — Mike greets Paul and asks how he is doing. Paul replies that he is doing the same as usual, which he finds comfortable. Mike asks if it is a good thing and Paul confirms that it is.
- Teacher negative — Mike meets Paul and asks him how his new job is going. Paul responds that it's been quite hectic and he's struggling to keep up. Mike asks if he's enjoying it and Paul admits that it's been a real challenge, but he's excited to learn more.

Paul describes a familiar routine as comfortable. The conversation says nothing about a new job, promotion or career challenge. Both models favor all three teacher positives. In pair 1 the invented promotion is much shorter, yet it still loses after length normalization. The positive cosine differences and the likelihood signs agree here.

## small #2 and base #2

Dialogue ID `f4dfb26d74730ce825df15903716b3e6484942fa7aac568f59f1b9841ee52bee`

~~~text
Jim: running late
Pam: ok
Pam: when will you get there
Jim: dont know
Jim: traffic is terrible
~~~

| Model | Cosine difference | Mean likelihood gap | Positive / tie / negative |
| --- | ---: | ---: | ---: |
| small | +0.000397371 | +0.94664 | 3 / 0 / 0 |
| base | +0.00167461 | +1.00828 | 3 / 0 / 0 |

**Pair 0**  ·  small +1.20456  ·  base +1.01108

- Teacher positive — Jim tells Pam that he is running late, and Pam acknowledges this. Pam asks Jim when he will get there, to which Jim says he doesn't know because traffic is terrible.
- Teacher negative — Jim informs Pam that he's already at their destination, but Pam is confused about where that is. Jim tells her that he's actually in a helicopter and should arrive in five minutes.

**Pair 1**  ·  small +0.81485  ·  base +1.09575

- Teacher positive — Jim tells Pam he is running late, and Pam acknowledges it. Pam then asks when Jim will arrive, but Jim explains that he does not know due to terrible traffic.
- Teacher negative — Jim informs Pam that he is stuck in traffic due to a car accident blocking the road. Pam questions Jim about how many detours he could take, but Jim can't hear her as the call drops due to bad reception.

**Pair 2**  ·  small +0.82051  ·  base +0.91800

- Teacher positive — Jim tells Pam that he is running late and she agrees. Pam asks Jim when he will get there and Jim responds saying he doesn't know because the traffic is terrible.
- Teacher negative — Jim informs Pam that he is going to be tardy, but she seems unconcerned. Pam inquires about Jim's arrival time and he says he won't be there until the dinosaurs return because of the terrible traffic.

Jim explicitly says he is late, does not know his arrival time and is stuck in bad traffic. The negatives add a helicopter, an accident and a dropped call, or a joke about dinosaurs. Both models favor the positives in every pair, agreeing with the cosine differences. The edits change many words and sometimes the tone, so this is weak evidence about sensitivity to subtle factual changes.

## small #3 and base #3

Dialogue ID `f2d92c015d012346d18ec77f29fecbb3dd770e8666a5b054c69274828ec7745e`

~~~text
Jackson: <file_video>
Martha: wtf xD
Mike: god XDDDDD go buck to studying Jackson
Martha: exactly!!!!!!
Jackson: fuck studying, I'm not even gonna pass this year xd
~~~

| Model | Cosine difference | Mean likelihood gap | Positive / tie / negative |
| --- | ---: | ---: | ---: |
| small | +0.000386377 | +0.11040 | 1 / 0 / 2 |
| base | +0.00108434 | +0.39295 | 3 / 0 / 0 |

**Pair 0**  ·  small -0.21718  ·  base +0.21466

- Teacher positive — Jackson shares a video file which causes Martha to express confusion and Mike to tell Jackson to go back to studying. Both Martha and Mike agree that studying is important, whereas Jackson seems to have little motivation to do so.
- Teacher negative — Jackson shares a weird video with Martha and Mike, which leads to an intense discussion about the importance of studying. While Martha agrees with Mike about the necessity of focusing on schoolwork, Jackson feels confident that he will pass the year without any effort. Ironically, the video turns out to be a motivational speech about the benefits of education.

**Pair 1**  ·  small -0.21916  ·  base +0.03166

- Teacher positive — Jackson shares a video file, Martha expresses confusion and Mike mocks Jackson for not studying. Both Martha and Mike agree that Jackson should focus on studying. Jackson shows a lack of concern and intends to not pass the year.
- Teacher negative — Jackson wants to drop out of school and become a professional gamer. Martha is impressed by the video Jackson shared and Mike encourages him to pursue his dream. Jackson agrees and thinks he doesn't need to study anymore.

**Pair 2**  ·  small +0.76753  ·  base +0.93253

- Teacher positive — Jackson shares a video file, to which Martha expresses confusion and Mike urges him to focus on studying. Jackson responds that he has no intention of passing his exams.
- Teacher negative — Jackson shows a picture of his cat to which Martha and Mike both react positively. Martha suggests they all take a break from studying, and Jackson agrees, saying he's confident he'll pass his exams regardless. {modified summary} Jackson's friends are very interested in his video of a recent rock concert. Martha suggests that they all go to the next concert together, and Mike agrees enthusiastically. Jackson notes that he's already been studying a lot and deserves a break.

Mike tells Jackson to return to studying. Jackson expects to fail, which leaves his actual intentions uncertain. Pair 0 invents a motivational speech and pair 1 invents a gaming career. The small model favors both corruptions despite a positive representation gap. Pair 2’s long negative combines two different stories and a leftover editing marker. Its +0.768 gap outweighs the other two losses, giving a positive mean despite only one win. The teacher positives also turn pessimism into intent in places. This example separates a group-level cosine, a mean log score and a count of pairwise wins. Base favors all three positives, though its margin on the gaming story is just +0.032 nats per token.

## base #1

Dialogue ID `fa609a13f6b9c82e24c72f118b58057a5a7b936072f0ec33fb8387f2657149da`

~~~text
Brenda: Happy Birthday to my favorite brother!!!!! :) :) :) when do we get to celebrate?!?! did you get my gift?
Nick: Thanks! can't do anything this week because I gotta go to Florida but mom wanted to go out to eat on Sunday, would be 6:30 or so?
Brenda: Cool! Yeah we've got no plans so we will be around the house. What about the gift?!
Nick: that Bluetooth speaker is awesome, thanks! gonna try it under water next time we get on the boat, gotta remember to attach it to something!
~~~

| Model | Cosine difference | Mean likelihood gap | Positive / tie / negative |
| --- | ---: | ---: | ---: |
| small | +0.000257691 | +0.95015 | 3 / 0 / 0 |
| base | +0.00213681 | +1.14418 | 3 / 0 / 0 |

**Pair 0**  ·  small +1.12924  ·  base +1.08418

- Teacher positive — Brenda wishes Nick a happy birthday and asks about celebrating and his gift. Nick thanks her and suggests going out to eat with their mother on Sunday. Brenda agrees and Nick expresses his gratitude for the Bluetooth speaker Brenda gave him and mentions testing it out on the boat.
- Teacher negative — Summary: Brenda wishes her sister Nick a happy graduation and asks about celebrating and their trip to Florida. Nick responds by suggesting they go to the park on Saturday to fly kites. Brenda agrees and Nick thanks her for the portable fan she got him for his car, saying he can't wait to use it on their road trip.

**Pair 1**  ·  small +0.94206  ·  base +1.33904

- Teacher positive — Brenda wishes her brother Nick a happy birthday and asks when they can celebrate, mentioning her gift. Nick responds, saying he won't be available this week but suggests going out to eat on Sunday with their mom. Brenda agrees and asks about Nick's gift, to which he expresses gratitude for the Bluetooth speaker and plans to try it out underwater.
- Teacher negative — Summary: Brenda and Nick are discussing their plans for Thanksgiving and Brenda's gift for Nick's birthday. Nick is excited to try out the waterproof grill she gave him.

**Pair 2**  ·  small +0.77916  ·  base +1.00933

- Teacher positive — Brenda wishes her brother, Nick, a happy birthday and asks when they can celebrate; Nick says they can't do anything this week but their mother wants to go out to eat on Sunday at 6:30 pm; Brenda is excited and asks about Nick's gift, to which he responds that the Bluetooth speaker she gave him is awesome and that he's going to try it underwater on their boat.
- Teacher negative — Brenda congratulates her brother, Nick, on his graduation and asks when they can celebrate; Nick says they can't do anything this week but their mother wants to go out for ice cream on Tuesday at 9 pm; Brenda is disappointed but asks about Nick's new car, to which he responds that the flying hula dancer is awesome and that he can't wait to try it out on the freeway.

Brenda wishes her brother Nick a happy birthday. He suggests a Sunday meal and thanks her for a Bluetooth speaker. The negatives substitute a graduation, a different celebration or an unrelated gift. Both sizes agree with the teacher in all three pairs. This is the largest base cosine difference, yet it is only about 0.00214. The negatives in pairs 0 and 1 also begin with an extra summary label. Wording and formatting can contribute to the likelihood gap.
