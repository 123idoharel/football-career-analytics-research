# 2. Theoretical Background: Machine Learning and Explainability

## 2.1. Machine Learning and Classification Tasks

Machine learning is a field concerned with developing methods that enable models to learn patterns from data and use them for prediction or decision-making without requiring every rule to be explicitly specified. The learning process involves parameter estimation or optimization of an objective function to identify relationships between input features and the target outcome (Jordan and Mitchell, 2015).

Three major approaches are commonly distinguished: supervised learning, in which target labels are available; unsupervised learning, which aims to identify structures and patterns in unlabeled data; and reinforcement learning, in which an agent learns to select actions based on rewards received from its environment. The present study employs supervised learning, specifically multiclass classification.

In classification tasks, a model learns from labeled examples how to assign observations to predefined classes. In career trajectory prediction, the input features describe early-career player information, whereas the label represents the player's status during a subsequent period. Although the career classes in this study have a conceptual ordering, the algorithms treat them as distinct categories rather than as ordered levels in an ordinal classification model.

Machine learning models differ in their complexity and ability to represent relationships between variables. Linear models rely on relatively simple structural assumptions, whereas tree-based models and neural networks can learn nonlinear relationships and complex interactions. However, greater complexity may complicate the interpretation of predictions and increase the risk of overfitting. It is therefore necessary to examine both predictive performance and the ability to explain model decisions.

## 2.2. Classification Algorithms

The study compares four algorithms representing different supervised learning approaches: Logistic Regression as a linear model, Random Forest and XGBoost as tree-based models, and a Multilayer Perceptron neural network.

Two major approaches to ensemble learning are Bagging and Boosting. In Bagging, multiple models are trained on different samples of the data, and their predictions are combined to improve prediction stability and reduce variance. In Boosting, models are constructed sequentially, with each stage intended to improve the combined predictions of the preceding stages. This distinction underlies the difference between Random Forest and XGBoost.

### 2.2.1. Logistic Regression

Logistic Regression is a statistical classification model in which the probability of belonging to a target class is calculated from a linear combination of input features. In the multiclass setting, the Softmax function can be used to transform linear scores into probabilities that sum to one (Bishop, 2006).

The model is relatively interpretable because the coefficients assigned to its input features can be examined. However, without appropriate feature engineering, its ability to represent nonlinear relationships and complex interactions is limited.

In the present study, Logistic Regression serves as a benchmark against which more complex algorithms are compared. This makes it possible to assess whether the additional flexibility of other models translates into improved predictive performance.

### 2.2.2. Random Forest

Random Forest is an ensemble algorithm that combines numerous decision trees. Each tree consists of decision nodes that partition the data according to feature values and leaf nodes that produce predictions. The trees are constructed using random samples of observations and subsets of features to reduce dependence among them (Breiman, 2001).

In classification, predictions may be combined through tree voting or by averaging predicted probabilities. When the probabilities produced by individual trees are averaged, the forest's probability estimate for class \(c\) can be expressed as:

\[
\hat{p}_c(x)=\frac{1}{B}\sum_{b=1}^{B}\hat{p}_{b,c}(x)
\]

where \(B\) is the number of trees and \(\hat{p}_{b,c}(x)\) is the probability assigned by tree \(b\) to class \(c\) for observation \(x\).

Combining numerous trees enables Random Forest to capture nonlinear relationships and interactions between features while reducing the variability associated with a single decision tree. Key parameters affecting its complexity include the number of trees, tree depth, the minimum number of observations required to split a node or form a leaf, and the number of features considered at each split.

### 2.2.3. XGBoost

XGBoost is an ensemble algorithm based on Gradient Boosting, in which decision trees are added sequentially to an existing model (Chen and Guestrin, 2016). At each stage, a new tree is constructed to reduce the loss function by progressively correcting the predictions of the combined model.

Unlike Random Forest, in which trees are constructed largely independently, Boosting establishes a relationship between successive learning stages. New trees are trained according to the errors or gradients of the objective function from previous stages.

XGBoost incorporates regularization and optimization mechanisms that control model complexity and improve training efficiency. Its principal parameters include the number of trees, their depth, learning rate, and observation subsampling ratio. Their selection influences the balance between fitting the training data and generalizing to new observations.

Like Random Forest, XGBoost can learn nonlinear relationships and feature interactions, but it does so through a different learning mechanism. Comparing these algorithms makes it possible to evaluate two major approaches to ensemble learning.

### 2.2.4. Multilayer Perceptron

An artificial neural network consists of computational units connected by learned weights. Each unit receives input values, calculates their weighted sum, and passes the result through an activation function. The operation of an individual neuron can be expressed as:

\[
h_j=f\left(\sum_i w_{ji}x_i+b_j\right)
\]

where \(x_i\) represents the input values, \(w_{ji}\) the weights, \(b_j\) the bias term, and \(f\) the activation function.

A Multilayer Perceptron (MLP) consists of an input layer, one or more hidden layers, and an output layer. Combining multiple layers and nonlinear activation functions enables the network to learn complex relationships that cannot be represented by a simple linear model.

During training, the weights are updated to minimize the loss function, typically using gradient-based optimization (Rumelhart et al., 1986). The network's learning capacity depends on factors including the number of layers, the number of neurons in each layer, the activation function, learning rate, and number of training epochs.

In the present study, the network is used to classify players into three career classes and represents a neural-network approach in comparison with linear and tree-based models.

## 2.3. Explainable Artificial Intelligence

Alongside the requirement for strong predictive performance, there is a growing need to understand how machine learning models generate their predictions. This need is particularly important when predictions may support professional and financial decisions. Complex models, including ensembles and neural networks, may produce accurate predictions, but their decision-making processes are not always transparent to users.

Explainable Artificial Intelligence (XAI) encompasses methods for examining relationships between input features and model outputs. These methods help identify which features receive importance in predictions, how they are associated with the direction of predictions, and whether consistent patterns emerge across observations.

In career trajectory prediction, model explainability may help clarify which player characteristics are associated with predictions of future career status. In addition to evaluating predictive performance, it is possible to examine whether predictions rely primarily on traditional performance metrics, advanced metrics, developmental features, or economic information.

However, a distinction must be made between explaining a prediction and establishing a causal relationship. Explanation methods describe how a model uses learned information; they do not prove that a particular feature causes a change in the outcome. Similarly, high feature importance does not, by itself, establish a feature's contribution to improving predictive performance.

## 2.4. Model Explainability Using SHAP

SHAP, an acronym for SHapley Additive exPlanations, is based on Shapley values from cooperative game theory (Lundberg and Lee, 2017). Under this framework, each input feature is treated as a participant in the prediction process, and its Shapley value describes its attributed contribution to the model output relative to a reference value.

The method uses an additive representation of predictions in which the model output is decomposed into a baseline value and contributions attributed to individual features. For class \(c\), this relationship can be expressed as:

\[
\hat{p}_c(x)\approx\phi_{0,c}+\sum_{j=1}^{M}\phi_{j,c}(x)
\]

where \(\hat{p}_c(x)\) is the probability assigned by the model to class \(c\), \(\phi_{0,c}\) is the reference value, and \(\phi_{j,c}(x)\) is the contribution attributed to feature \(j\) for the observation. In the present study, these explanations refer to the probabilities produced by the model.

The exact computation of Shapley values may require evaluating a very large number of feature combinations. Consequently, complex models commonly employ approximation algorithms and methods, including approaches designed for tree-based models and general approaches based on sampling or permutations.

In multiclass classification, SHAP values can be calculated separately for each class. To derive a measure of global importance, the mean absolute contribution of a feature can be calculated across observations. This quantity reflects the average magnitude of the feature's contribution to model output, irrespective of its direction for any particular observation.

In the present study, SHAP is used to explain Random Forest, XGBoost, and MLP models. This analysis enables feature importance to be examined for the different career classes and facilitates comparisons of importance patterns across models. Details concerning the explanation algorithm actually used, reference population, explained observations, and aggregation of feature importance are provided in Chapter 5.

Finally, SHAP values reflect relationships learned by the model from training data rather than the causal effects of player characteristics on future success. Accordingly, the explanatory analysis serves to interpret model predictions, not to establish causal conclusions about career trajectories.
