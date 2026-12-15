# Neural audience suggestions

This local Python service suggests department, study group, residence and funding restrictions for a staff notice. It uses small feed-forward neural networks trained with backpropagation. It does not read student profiles, publish notices or decide who receives them.

## Run

Python 3 is the only requirement. From the project root, start the service in its own terminal.

```bash
python3 ml-service/server.py
```

The API connects to `http://127.0.0.1:8090` by default. Set `ML_SERVICE_URL` in the backend environment to change the address. `ML_HOST` and `ML_PORT` configure the Python listener. Keep this service on a private network. It has no public authentication of its own.

Start the existing backend and frontend as described in the root README. In the staff workspace, enter a title and content, select **Suggest audience with AI**, review the results, and apply the suggested fields if appropriate. Existing fields without a suggestion are left unchanged. Gender is always selected manually. Department administrators remain limited to their assigned department.

## How it works

1. Text is lowercased and common level spellings such as “Level Four” and “NTA 4” are normalized.
2. Word and bigram counts are normalized and passed through a 24-unit tanh hidden layer.
3. Three softmax heads score department, study group and residence independently. A field is withheld when the best class is unrestricted or its score is below 0.65.
4. A separate 16-unit neural network scores funding wording for Private, HESLB loan or Government sponsored. It withholds suggestions below 0.8 or when the notice is unrestricted.
5. The Spring API validates suggested labels against the campus directory and staff scope. Staff review and save the draft explicitly. Existing backend eligibility rules control delivery.

Scores are model outputs and are not calibrated probabilities of correctness. The training data is synthetic and small. It cannot reliably interpret ambiguous language, negation, multiple audiences or new departments. A missing suggestion does not mean all students. Review every field, especially before publishing an unrestricted notice.

## Train and test

```bash
python3 ml-service/train.py
python3 ml-service/train_loan.py
python3 -m unittest discover -s ml-service -p 'test_*.py'
```

Training uses a fixed random seed and writes `model.json`. The reported held-out accuracy uses a different event title with the same synthetic audience phrases and label combinations. It is a basic implementation check, and cannot measure real campus performance. Collect consented, reviewed examples and evaluate on distinct real notices before deployment. No student records are included in the training set. Funding type is student-declared. Older profiles with previous funding values keep those values until updated and cannot match notices targeting the new categories. The model reads notice text only and does not infer a student’s funding status.

## Study for the mentor review

- [3Blue1Brown neural networks](https://www.3blue1brown.com/neural-networks) introduces layers, weights and how training works. Relate these to the hidden layer in `model.py`.
- [StatQuest on cross entropy](https://www.youtube.com/watch?v=6ArSys5qHAU) explains the loss used by the classifier. In this implementation the softmax output error supplies the training gradient.
- [StatQuest video index](https://statquest.org/video_index) includes the neural network lessons on softmax and backpropagation.

Practice explaining one notice from text through the three output fields, then explain why the backend still checks the approved audience.
